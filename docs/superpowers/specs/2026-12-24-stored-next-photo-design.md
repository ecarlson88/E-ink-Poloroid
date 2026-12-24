# The magnet keeps its next photo (2026-12-24, approved by Erik)

**Why.** After a press or a shake nothing happens for many seconds (double-press window, Wi-Fi, download)
before the panel starts to change. The panel's flashing should be the "it heard me" sign.

**What Erik approved.** The next photo waits in flash and is drawn at once; the one after it is downloaded
afterwards. "Show next" on the page must not drop the stored photo: it comes right after the picked one.
A press or shake before the magnet has been online again still shows the stored photo first.

**Approaches.** (1) Store the next photo: chosen, no new parts. (2) A loading icon: rejected, the panel has
no documented partial update, so an icon is a full refresh of about 29 s. (3) An LED: another part to solder
and show through the case, and the photo starts no sooner.

## Server
- A photo leaves the magnet's queue only when shown. Storing it leaves it at the head, so a "show next"
  pick lands in front of it and it follows.
- `GET /api/device/next` (show now): takes the head off the queue, as before. Old firmware keeps working.
- `GET /api/device/upcoming` (store for later): sends the head without taking it off.
- Both accept `have=<tag>` (304 instead of a download when the head is what the magnet holds) and
  `shown=<id>&seq=<n>` (a stored photo was drawn; a repeated seq is ignored, so a lost reply is harmless).
  Both answer with `X-Photo-Tag: <id>-<hash of the frame>`: a new crop changes the tag.
- `stored_id` per magnet, so the page can say when a shake shows another photo than "Next up".

## Magnet
- Store: the unused second app slot (no OTA here). Header sector (tag, CRC) written last, erased when used.
- Press or shake with a stored photo: draw it, then Wi-Fi: report it, store the next.
- Press: drawing starts inside the 5 s double-press window; a second press restarts the chip into setup.
- Daily wake, or nothing stored: Wi-Fi, `next`, `upcoming`, Wi-Fi off, store, draw.
- Pairing clears the store. Wi-Fi and drawing never overlap (battery sag).
