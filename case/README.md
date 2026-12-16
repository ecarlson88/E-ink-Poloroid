# Case (Task 7)

The case to build is the **acrylic-front case for the ESP32-S3 Super Mini**, **65.9 x 97.19 x 7.15**:
a 1 mm hand-cut acrylic sheet (64.0 x 95.29) with its border painted on the back as the mask, set into
a 0.8 lip on one FDM tray (square sheet, 0.8 outer corners), a separate chin strip, six 8 mm disc
magnets, the DESPI-E01 adapter flat in the chin with its inductor facing the front, the Super Mini
upright at the bottom right (mounting A: parts toward the back, USB-C flush with the bottom edge), and
setup by the reset double press on a flexing flap in the back.

- **CAD, print files, checks and renders:** `solidcraft/` (see its README).
- **Cutting and paint-mask template:** `acrylic_template.pdf` (1:1, US Letter; fits A4), from
  `acrylic_template.py`, which reads `solidcraft/acrylic_sheet.svg`. Rerun it after a rebuild:
  `python3 case/acrylic_template.py` (needs matplotlib).
- **Part sizes:** `docs/case-dimensions.md` (datasheets) and Erik's measurements in the parameter comments.

Earlier layouts and cases (layout v1, the XIAO acrylic case, the 2D layout scripts) are in
`archive/case/`.
