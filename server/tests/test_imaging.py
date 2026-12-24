import io

import pytest
from PIL import Image

import imaging
from imaging import INKS, PALETTE, default_crop, frame_picture, frame_to_image, photo_size, render_frame, validate_crop

FRAME_BYTES = 172_800
RED = PALETTE[3]
PICTURE_PIXELS = 480 * 640   # the 3:4 picture: the first 640 portrait rows (Erik: 3:4)
MARGIN_PIXELS = 480 * 80     # the 80 rows at the ribbon end


def _portrait(frame: bytes) -> list[int]:
    """A frame (the panel's line order) -> portrait nibbles, row by row, ribbon at the bottom:
    line x holds column x from the ribbon end, high nibble first."""
    lines = _nibbles(frame)
    return [lines[x * 720 + 719 - y] for y in range(720) for x in range(480)]


def _png(img: Image.Image, **save_kwargs) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", **save_kwargs)
    return buf.getvalue()


def _jpeg(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def _nibbles(frame: bytes) -> list[int]:
    out = []
    for b in frame:
        out.append(b >> 4)
        out.append(b & 0x0F)
    return out


def test_frame_length():
    photo = _jpeg(Image.new("RGB", (800, 600), (120, 90, 60)))
    assert len(render_frame(photo)) == FRAME_BYTES


def test_solid_colors_are_exact():
    """The picture fills the first 640 rows; the 80 rows at the ribbon end stay white."""
    margin = [1] * MARGIN_PIXELS
    black = render_frame(_png(Image.new("RGB", (480, 640), PALETTE[0])))
    white = render_frame(_png(Image.new("RGB", (480, 640), PALETTE[1])))
    red = render_frame(_png(Image.new("RGB", (480, 640), RED)))
    assert _portrait(black) == [0] * PICTURE_PIXELS + margin
    assert white == b"\x11" * FRAME_BYTES
    assert _portrait(red) == [3] * PICTURE_PIXELS + margin


def test_picture_at_the_other_end_when_rows_last(monkeypatch):
    monkeypatch.setattr(imaging, "PICTURE_ROWS_FIRST", False)
    red = render_frame(_png(Image.new("RGB", (480, 640), RED)))
    assert _portrait(red) == [1] * MARGIN_PIXELS + [3] * PICTURE_PIXELS


def test_wide_photo_fills_the_picture():
    frame = render_frame(_png(Image.new("RGB", (1000, 300), RED)))
    assert 1 not in _portrait(frame)[:PICTURE_PIXELS]


def test_exif_rotation_applied():
    img = Image.new("RGB", (600, 400), PALETTE[3])
    img.paste(Image.new("RGB", (300, 400), PALETTE[5]), (300, 0))  # right half blue
    exif = Image.Exif()
    exif[0x0112] = 6  # display rotated 90 degrees clockwise
    frame = render_frame(_png(img, exif=exif))
    nibbles = _portrait(frame)[:PICTURE_PIXELS]
    half = len(nibbles) // 2
    top, bottom = nibbles[:half], nibbles[half:]
    assert top.count(3) > 0.9 * len(top)
    assert bottom.count(5) > 0.9 * len(bottom)


def test_rejects_non_image():
    with pytest.raises(ValueError):
        render_frame(b"hello")


def test_rejects_decompression_bomb():
    with pytest.raises(ValueError):
        render_frame(_png(Image.new("1", (10_000, 10_000))))



def test_frame_to_image_round_trips_exact_pixels():
    """Palette-colored 1-px stripes, different in the top and bottom halves,
    must come back pixel for pixel (catches nibble-order and row mistakes)."""
    img = Image.new("RGB", (480, 640))
    top, bottom = (PALETTE[0], PALETTE[2]), (PALETTE[5], PALETTE[3])
    for y in range(640):
        pair = top if y < 320 else bottom
        for x in range(480):
            img.putpixel((x, y), pair[x % 2])
    frame = render_frame(_png(img))
    out = frame_to_image(frame, PALETTE)
    assert out.mode == "RGB" and out.size == (480, 720)
    assert out.crop((0, 0, 480, 640)).tobytes() == img.tobytes()
    assert frame_picture(frame, PALETTE).tobytes() == img.tobytes()     # just the picture region


# --- Crop (Erik: the user can move the 3:4 crop around) ---------------------------------------

def _halves(w=1200, h=600):
    """Left half red, right half blue."""
    img = Image.new("RGB", (w, h), RED)
    img.paste(Image.new("RGB", (w // 2, h), PALETTE[5]), (w // 2, 0))
    return _png(img)


def test_default_crop_is_centred_3_4():
    c = default_crop(1200, 600)
    assert c["h"] == 1 and abs(c["w"] * 1200 / (c["h"] * 600) - 0.75) < 1e-9
    assert abs(c["x"] + c["w"] / 2 - 0.5) < 1e-9 and c["y"] == 0
    tall = default_crop(600, 1200)
    assert tall["w"] == 1 and abs(tall["y"] + tall["h"] / 2 - 0.5) < 1e-9


def test_crop_selects_that_part_of_the_photo():
    w = 600 * 0.75 / 1200            # a full-height 3:4 crop of a 1200 x 600 photo
    left = render_frame(_halves(), {"x": 0.0, "y": 0.0, "w": w, "h": 1.0})
    right = render_frame(_halves(), {"x": 1 - w, "y": 0.0, "w": w, "h": 1.0})
    assert set(_portrait(left)[:PICTURE_PIXELS]) == {3}
    assert set(_portrait(right)[:PICTURE_PIXELS]) == {5}


def test_crop_must_be_inside_the_photo_and_3_4():
    w = 600 * 0.75 / 1200
    assert validate_crop({"x": 0.1, "y": 0, "w": w, "h": 1}, 1200, 600)
    for bad in ({"x": 0.9, "y": 0, "w": w, "h": 1},           # runs off the right edge
                {"x": 0, "y": 0, "w": 0.5, "h": 1},            # not 3:4
                {"x": 0, "y": 0, "w": 0, "h": 0},              # empty
                {"x": 0, "y": 0, "w": w},                      # missing a field
                {"x": "a", "y": 0, "w": w, "h": 1}):           # not a number
        with pytest.raises(ValueError):
            validate_crop(bad, 1200, 600)


def test_photo_size_is_upright():
    img = Image.new("RGB", (600, 400))
    exif = Image.Exif()
    exif[0x0112] = 6
    assert photo_size(_png(img, exif=exif)) == (400, 600)


def test_heic_photo_is_read():
    """iPhone photos arrive as HEIC (Erik's first uploads were refused with 400)."""
    pillow_heif = pytest.importorskip("pillow_heif", reason="pillow-heif is a server dependency")
    buf = io.BytesIO()
    pillow_heif.from_pillow(Image.new("RGB", (300, 400), (255, 0, 0))).save(buf, quality=90)
    heic = buf.getvalue()
    assert photo_size(heic) == (300, 400)
    frame = render_frame(heic, default_crop(300, 400))
    assert len(frame) == len(render_frame(_png(Image.new("RGB", (300, 400), (255, 0, 0)))))


def test_frame_is_in_the_panel_line_order():
    """Bench (Task 1 Step 4): the panel takes 480 lines of 720 pixels along its long side.
    Line n is portrait column x = n (ribbon at the bottom), and each line starts at the
    ribbon end, so byte n*360 + k holds portrait pixels (n, 719 - 2k) and (n, 718 - 2k),
    the first of them in the high nibble."""
    photo = Image.new("RGB", (300, 400), PALETTE[1])
    photo.paste(PALETTE[3], (0, 0, 30, 40))          # red block at the top-left of the picture
    frame = render_frame(_png(photo))
    line_bytes = 720 // 2
    assert frame[0 * line_bytes + 359] == 0x33        # (0, 0) and (0, 1): top-left, red
    assert frame[479 * line_bytes + 359] == 0x11      # top-right, white
    assert frame[0] == 0x11                           # (0, 719): bottom-left, white
    img = frame_to_image(frame)                       # previews decode the same order
    assert img.getpixel((0, 0)) == INKS[3] and img.getpixel((479, 0)) == INKS[1]


# --- Dithering with the panel's real ink colors (Erik, 2026-12-23) ------------------------------

def _light(v: float) -> float:
    """sRGB 0..255 -> linear light 0..1 (what the eye averages when dots blend)."""
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


@pytest.mark.parametrize("rgb", [(128, 128, 128), (60, 60, 60), (200, 200, 200),
                                 (205, 155, 125), (141, 95, 70), (90, 110, 80)])
def test_dots_blend_to_the_photo_color(rgb):
    """Seen from a distance, the ink dots average (in light) to the photo's color, squeezed
    into the range between the panel's black and white. (Colors the inks can mix: a lighter
    skin tone such as (224, 172, 140) would need more than 100 % ink.)"""
    frame = render_frame(_png(Image.new("RGB", (480, 640), rgb)))
    dots = _portrait(frame)[:PICTURE_PIXELS]
    for c in range(3):
        black, white = INKS[0][c], INKS[1][c]
        want = _light(black + rgb[c] * (white - black) / 255)
        got = sum(dots.count(n) * _light(ink[c]) for n, ink in INKS.items()) / len(dots)
        assert abs(got - want) < 0.01, (c, got, want)


def test_previews_show_the_ink_colors():
    frame = render_frame(_png(Image.new("RGB", (480, 640), RED)))
    assert frame_picture(frame).getpixel((10, 10)) == INKS[3]


def test_new_ink_colors_change_the_render_key(monkeypatch):
    before = imaging.render_key()
    monkeypatch.setitem(imaging.INKS, 3, (140, 25, 10))
    assert imaging.render_key() != before
