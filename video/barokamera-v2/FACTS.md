# Facts and measurements

| Claim on screen | Source / method |
|---|---|
| The specimen is a real H&E-stained tissue section | Aperio test slide CMU-1 (region 2220×2967 px), CC0, OpenSlide test data; copy taken from the Hugging Face dataset RendeiroLab/LazySlide-data (`sample.svs`), sha256 ed92d5a9…c8a7, identical to the OpenSlide file per WSILabs/wsi-fixtures provenance. Tissue type is not documented by the source, so the film says only «to‘qima namunasi». |
| Pixel size 0.499 µm | Slide metadata `MPP = 0.4990`; scan magnification `AppMag = 20` (shown as «20×») |
| Scale bar and field of view | screen width 1080 px × 0.499 µm ÷ camera zoom |
| Slide photo registration | scanner AOI box in the macro photo (x 399–753, y 62–323 px) + region offset [42673, 5576+100] in the 46920×33014 scan; refined by normalised cross-correlation (r = 0.95, offset +12, +4 macro px) |
| Nucleus «6,4 µm» | dark (R < 115) round blob at level-0 (1219.6, 1973.5); area 130 px → equivalent-circle diameter 12.9 px × 0.499 µm = 6.4 µm. Threshold-dependent; a size, not a diagnosis. |
| Barokamera lines, benefits | the clinic's approved script (not measured, shown as labels, not readings) |
