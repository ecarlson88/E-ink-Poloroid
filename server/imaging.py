"""Turn any photo into the 480x720, 4-bit-per-pixel frame the panel takes.

The case (Erik: acrylic front, 3:4 picture) masks the end of the panel at the ribbon, so a
photo fills a 480 x 640 (3:4) picture at the other end of the frame and the remaining 80 rows
stay white. Which part of the photo is used is a crop the user can move (stored per photo,
as fractions of the upright photo); the default is a centred 3:4 crop."""
import hashlib
import io
import json
import warnings

from PIL import Image, ImageOps, UnidentifiedImageError
from pillow_heif import register_heif_opener

register_heif_opener()   # iPhone photos are HEIC

WIDTH, HEIGHT = 480, 720
PICTURE_W, PICTURE_H = 480, 640          # the 3:4 picture the case shows
# True: the picture fills the first 640 rows of the portrait picture, the end away from the
# ribbon (portrait row 0 is the panel edge opposite the ribbon: confirmed in Task 1 Step 4).
PICTURE_ROWS_FIRST = True
CROP_RATIO_TOLERANCE = 0.02              # how far a crop may be from 3:4 (rounding in the browser)
MAX_PIXELS = 50_000_000
UNREADABLE = "not a photo the server can read (use JPEG, PNG, WebP or HEIC)"

# Nibble value -> the pure color that asks for that ink. A pixel of exactly this color (flat
# graphics, the setup screen) becomes solid ink, with no dots.
PALETTE: dict[int, tuple[int, int, int]] = {
    0: (0, 0, 0),        # black
    1: (255, 255, 255),  # white
    2: (255, 255, 0),    # yellow
    3: (255, 0, 0),      # red
    5: (0, 0, 255),      # blue
    6: (0, 255, 0),      # green
}

# Nibble value -> what that ink looks like on the panel (sRGB). Photos are dithered against these
# and previews are drawn in them. Measured on Erik's panel from his photo of the swatch beside
# white paper (Task 4 Step 6, 2026-12-24; paper taken as 90 % white; black made neutral).
INKS: dict[int, tuple[int, int, int]] = {
    0: (22, 22, 22),
    1: (174, 198, 193),
    2: (205, 202, 0),
    3: (125, 17, 5),
    5: (0, 67, 151),
    6: (0, 86, 68),
}

# Which pixel is the high nibble: True = the first of the two along the panel's line (the
# pixel nearer the ribbon; see pack_nibbles). Confirmed on the bench in Task 1 Step 4. The
# name is the plan's, from before the bench showed the lines run along the long side.
HIGH_NIBBLE_IS_LEFT = True

# Bump when render_frame changes in a way PALETTE, INKS and HIGH_NIBBLE_IS_LEFT
# do not capture (for example a new dither), so stored frames get re-rendered.
RENDER_VERSION = 4   # 3: frames in the panel's line order; 4: dithered in linear light, real inks


def render_key() -> str:
    """Fingerprint of everything that decides a frame's bytes."""
    settings = {
        "version": RENDER_VERSION,
        "size": [WIDTH, HEIGHT],
        "palette": {str(k): list(v) for k, v in sorted(PALETTE.items())},
        "inks": {str(k): list(v) for k, v in sorted(INKS.items())},
        "high_nibble_is_left": bool(HIGH_NIBBLE_IS_LEFT),
        "picture": [PICTURE_W, PICTURE_H, bool(PICTURE_ROWS_FIRST)],
    }
    return hashlib.sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()


def _to_light(v: float) -> float:
    """sRGB 0..255 -> linear light 0..1. Dots blend in light, so the dither works in it."""
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


_GRID = 32        # the nearest-ink table has _GRID steps per channel
_STEPS = 1023     # linear light is looked up in this many steps


def _nearest_ink_table() -> bytes:
    """For each cell of a _GRID^3 color cube (gamma-encoded, r then g then b), the nibble of
    the ink that looks nearest (green weighs most, as the eye does)."""
    inks = [(n, [c / 255 for c in rgb]) for n, rgb in sorted(INKS.items())]
    mids = [(i + 0.5) / _GRID for i in range(_GRID)]
    return bytes(
        min(inks, key=lambda k: 2 * (r - k[1][0]) ** 2 + 4 * (g - k[1][1]) ** 2 + 3 * (b - k[1][2]) ** 2)[0]
        for r in mids for g in mids for b in mids)


def _dither(img: Image.Image) -> bytes:
    """RGB image -> one nibble per pixel, row by row: Floyd-Steinberg error diffusion in linear
    light with the inks' real colors, rows in alternating directions (no diagonal worms).
    The photo is first squeezed into the range between the panel's black and white."""
    w, h = img.size
    raw = img.tobytes()
    pure = {bytes(rgb): n for n, rgb in PALETTE.items()}
    red, green, blue = ([_to_light(INKS[0][c] + v * (INKS[1][c] - INKS[0][c]) / 255) for v in range(256)]
                        for c in range(3))
    ink_light = {n: tuple(_to_light(c) for c in rgb) for n, rgb in INKS.items()}
    nearest = _nearest_ink_table()
    cell = [min(_GRID - 1, int((i / _STEPS) ** (1 / 2.2) * _GRID)) for i in range(_STEPS + 1)]
    # Carried error may pass black and white by this much. Cutting it at 0 and 1 loses color; no
    # limit lets colors the inks cannot mix pile up error and smear it into their neighbours.
    low, high = -0.25, 1.25
    out = bytearray(w * h)
    # Error carried into the next row, per channel, with a spare cell at each end.
    next_r, next_g, next_b = ([0.0] * (w + 2) for _ in range(3))
    for y in range(h):
        row_r, row_g, row_b = next_r, next_g, next_b
        next_r, next_g, next_b = ([0.0] * (w + 2) for _ in range(3))
        step = 1 if y % 2 == 0 else -1
        er = eg = eb = 0.0                   # error carried along this row
        for x in range(w) if step == 1 else range(w - 1, -1, -1):
            at = (y * w + x) * 3
            nibble = pure.get(raw[at:at + 3])
            if nibble is not None:           # a pure color: solid ink, and no error either way
                out[y * w + x] = nibble
                er = eg = eb = 0.0
                continue
            i = x + 1
            r = min(high, max(low, red[raw[at]] + er + row_r[i]))
            g = min(high, max(low, green[raw[at + 1]] + eg + row_g[i]))
            b = min(high, max(low, blue[raw[at + 2]] + eb + row_b[i]))
            nibble = nearest[(cell[int(min(1.0, max(0.0, r)) * _STEPS)] * _GRID
                              + cell[int(min(1.0, max(0.0, g)) * _STEPS)]) * _GRID
                             + cell[int(min(1.0, max(0.0, b)) * _STEPS)]]
            out[y * w + x] = nibble
            ink = ink_light[nibble]
            r -= ink[0]
            g -= ink[1]
            b -= ink[2]
            er, eg, eb = r * 7 / 16, g * 7 / 16, b * 7 / 16
            for j, part in ((i - step, 3 / 16), (i, 5 / 16), (i + step, 1 / 16)):
                next_r[j] += r * part
                next_g[j] += g * part
                next_b[j] += b * part
    return bytes(out)


def _upright(photo: bytes) -> Image.Image:
    """Decode a photo, turn it upright and flatten transparency onto white.
    Raises ValueError for unusable input."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            img = Image.open(io.BytesIO(photo))
            if img.width * img.height > MAX_PIXELS:
                raise ValueError("image has too many pixels")
            img.load()
    except ValueError:
        raise
    except UnidentifiedImageError as exc:
        raise ValueError(UNREADABLE) from exc
    except (Image.DecompressionBombError,
            Image.DecompressionBombWarning, OSError) as exc:
        raise ValueError(f"not a usable image: {exc}") from exc

    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        flat = Image.new("RGB", img.size, (255, 255, 255))
        flat.paste(img, mask=img.getchannel("A"))
        img = flat
    else:
        img = img.convert("RGB")
    return img


def photo_size(photo: bytes) -> tuple[int, int]:
    """Width and height of the photo once turned upright (what crops are relative to)."""
    return _upright(photo).size


def default_crop(w: int, h: int) -> dict:
    """The largest centred 3:4 crop of a w x h photo, as fractions."""
    target = PICTURE_W / PICTURE_H
    if w / h > target:                       # wider than 3:4: use the full height
        cw = target * h / w
        return {"x": (1 - cw) / 2, "y": 0.0, "w": cw, "h": 1.0}
    ch = w / (target * h)
    return {"x": 0.0, "y": (1 - ch) / 2, "w": 1.0, "h": ch}


def validate_crop(crop, w: int, h: int) -> dict:
    """Check a crop {x, y, w, h} (fractions of a w x h upright photo): inside the photo and
    3:4. Returns it with float values, or raises ValueError."""
    try:
        c = {k: float(crop[k]) for k in ("x", "y", "w", "h")}
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("a crop needs numbers x, y, w and h") from exc
    eps = 1e-6
    if c["w"] <= 0 or c["h"] <= 0 or c["x"] < -eps or c["y"] < -eps \
            or c["x"] + c["w"] > 1 + eps or c["y"] + c["h"] > 1 + eps:
        raise ValueError("the crop must lie inside the photo")
    ratio = (c["w"] * w) / (c["h"] * h)
    if abs(ratio / (PICTURE_W / PICTURE_H) - 1) > CROP_RATIO_TOLERANCE:
        raise ValueError("the crop must be 3:4")
    return c


def _picture(img: Image.Image, crop: dict | None) -> Image.Image:
    """Cut the crop out of an upright image and scale it to the picture size."""
    w, h = img.size
    c = validate_crop(crop, w, h) if crop is not None else default_crop(w, h)
    box = (round(c["x"] * w), round(c["y"] * h), round((c["x"] + c["w"]) * w), round((c["y"] + c["h"]) * h))
    return img.crop(box).resize((PICTURE_W, PICTURE_H), Image.Resampling.LANCZOS)


def picture_image(photo: bytes, crop: dict | None = None) -> Image.Image:
    """The picture in true color (what the web page shows for a photo)."""
    return _picture(_upright(photo), crop)


def render_frame(photo: bytes, crop: dict | None = None) -> bytes:
    """Return exactly 172,800 bytes for the panel, or raise ValueError.
    crop: fractions of the upright photo (validated); None = centred 3:4."""
    pic = _picture(_upright(photo), crop)
    img = Image.new("RGB", (WIDTH, HEIGHT), PALETTE[1])
    img.paste(pic, (0, 0) if PICTURE_ROWS_FIRST else (0, HEIGHT - PICTURE_H))
    return pack_nibbles(_dither(img))


def pack_nibbles(portrait: bytes) -> bytes:
    """Portrait nibbles (480 x 720, row by row, ribbon at the bottom) -> the panel's frame.
    Bench (Task 1 Step 4): the panel takes 480 lines of 720 pixels along its long side;
    line n is portrait column x = n, and each line starts at the ribbon end (y = 719)."""
    lines = Image.frombytes("L", (WIDTH, HEIGHT), portrait).transpose(Image.Transpose.ROTATE_270)
    nibbles = lines.tobytes()            # 720 x 480: row n = line n, from the ribbon end
    first, second = nibbles[0::2], nibbles[1::2]
    if not HIGH_NIBBLE_IS_LEFT:
        first, second = second, first
    return bytes((a << 4) | b for a, b in zip(first, second))


def frame_to_image(frame: bytes, colors: dict[int, tuple[int, int, int]] | None = None) -> Image.Image:
    """Decode a packed frame back to an RGB image, as the panel will draw it (in INKS, or in
    the given nibble colors)."""
    if len(frame) != WIDTH * HEIGHT // 2:
        raise ValueError("frame has the wrong length")
    high = bytes(b >> 4 for b in range(256))
    low = bytes(b & 0x0F for b in range(256))
    first, second = frame.translate(high), frame.translate(low)
    if not HIGH_NIBBLE_IS_LEFT:
        first, second = second, first
    nibbles = bytearray(WIDTH * HEIGHT)
    nibbles[0::2], nibbles[1::2] = first, second
    lut = [0] * 768
    for nibble, rgb in (colors or INKS).items():
        lut[nibble * 3:nibble * 3 + 3] = rgb
    img = Image.frombytes("P", (HEIGHT, WIDTH), bytes(nibbles))   # the panel's lines
    img.putpalette(lut)
    return img.convert("RGB").transpose(Image.Transpose.ROTATE_90)  # back to portrait


def frame_picture(frame: bytes, colors: dict[int, tuple[int, int, int]] | None = None) -> Image.Image:
    """Just the picture region of a frame, decoded (the magnet preview)."""
    img = frame_to_image(frame, colors)
    top = 0 if PICTURE_ROWS_FIRST else HEIGHT - PICTURE_H
    return img.crop((0, top, PICTURE_W, top + PICTURE_H))


def preview_original(photo: bytes, max_side: int = 1600) -> Image.Image:
    """The whole photo, upright, scaled down to at most max_side: what the crop editor shows."""
    img = _upright(photo)
    img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    return img
