# E47 plates, emitted by code

Four plates rebuilt from code. The script that draws each plate computes every numeral on it; none is transcribed. The footer of each plate records the SHA-256 of its generating files and the UTC time of the run.

| Plate | Generator | What it computes |
|---|---|---|
| `out/E47_crystal_plate.png` | `e47_crystal_plates.py` | The canonical 47-face crystal C₄₇, from the rule in `../validation/e47_canonical_47face_crystal.py`. The mesh is checked against `website/data/e47_47facet_crystal.obj`. |
| `out/E47_band_plate.png` | `e47_crystal_plates.py` | The equatorial band: the facets cut by the plane z = 0, with its section, rims and Euler characteristic. |
| `out/E47_pyramid_plate.png` | `e47_crystal_plates.py` | The radial map x ↦ x/g_P(x) onto a pyramid with height : base = 7 : 11. The facet images are computed exactly, and their areas sum to the pyramid's surface area. |
| `out/E47_framework_plate.png` | `e47_framework_plate.py` | The leakage diagnostic Δ = ‖(I − P)TP‖₂ on the 125-dimensional carrier with P = P₄₇, and the (15/17)ⁿ contraction. |

`e47_crystal_geometry.py` is the shared geometry engine for the first three plates.

## Regenerate

```
pip install numpy scipy matplotlib fonttools playwright
python research/e47/plates/e47_crystal_plates.py
python research/e47/plates/e47_framework_plate.py
```

Each script prints its checks and exits nonzero if any check fails. Rendering uses headless Chrome through Playwright; set `CHROME` to point at a Chrome binary, or let Playwright use its own Chromium. The fonts are TeX Gyre Termes, DejaVu Serif and DejaVu Math TeX Gyre. Before rendering, each script checks that every character on its plates exists in those fonts.

Evidence class E0 + E1. No physical crystal, device or material is claimed.
