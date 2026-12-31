# Reference results (check your answers against these)

Processed on 29 Dec 2026 with OpenDroneMap (the engine inside WebODM), 4-core / 16 GB cloud computer.
Your numbers will differ a little because you draw your own outlines. Within about 10 % is a good result.

## Headline (Pile B, excavated soil heap)

**184 m³ loose (range 168 to 198 m³) ≈ 148 m³ in-situ ≈ 280 t ≈ 19 tipper loads of 10 m³ (about 15 t each).**
Adopted value is the Python ring-base result; WebODM (178 to 181 m³) and cross-sections (184 m³) are the checks.
Swell 0.25, shrinkage 0.10 and bank density 1.9 t/m³ are textbook values for common earth, not tested.

## Processing summary

| Item | Run 1 (camera GPS as recorded) | Run 2 (geo.txt, used for all volumes) |
|---|---|---|
| Photos used | 77 of 77 | 77 of 77 |
| Processing time | 29 min | 28 min |
| Site slope | about 80 % (40°) — wrong | about 4 % |
| Model scale relative to run 2 | 1.266 (stretched 27 %) | 1.000 |
| Pipe length | about 3.1 m in 3D (2.46 m × 1.266; not a standard size) | 2.44 to 2.49 m on the orthophoto, median 2.46 m (standard 8 ft = 2.44 m) |
| Pile B volume | about 430 m³ — wrong | 184 m³ |
| Mean reprojection error | 0.99 px | 0.99 px |
| Area mapped | — | about 1.07 ha |
| Average GSD | — | 1.7 cm (about 1.0 cm early photos, 1.7 cm late photos) |
| Camera height above ground | — | about 29 m rising to 51 m (GPS said about +106 m) |

Run 1 and run 2 are the same shape: a 3D similarity fit between their 77 camera positions gives scale 1.266,
rotation 40.0°, fit error 1 cm. The bad GPS heights changed only the scale and the tilt — but scale is cubed in volume.

ODM settings: `--dsm --dtm --dem-resolution 5 --orthophoto-resolution 3 --pc-quality medium --feature-quality high`,
plus `--geo geo.txt` for run 2 (exact commands in `odm_command.txt`).

## Test cone (known answer 418.9 m³)

| Method | Base | Volume (m³) | Error |
|---|---|---|---|
| WebODM | Triangulate | 428.0 | +2.2 % |
| WebODM | Plane | 420.8 | +0.5 % |
| WebODM | Average | 420.8 | +0.5 % |
| WebODM | Lowest | 509.2 | +21.6 % |
| WebODM | Highest | 328.9 | −21.5 % |
| Python | Plane in 1 m ring | 418.9 | 0.0 % |
| Cross-sections | Average end area / prismoidal | 418.9 / 419.2 | 0.0 % / +0.1 % |
| Spot-level grid | 1 m | 419.3 | +0.1 % |

## Pile B — excavated soil heap

Outline `inputs/pileB_soil_outline.geojson`: 218.3 m², drawn about 1 m outside the dark soil. Highest point
2.35 m above base. Ground around it is rough: ±0.15 m.

| Method | Base | Volume (m³) |
|---|---|---|
| WebODM | Triangulate (default) | 179.5 |
| WebODM | Plane | 178.4 |
| WebODM | Average | 180.8 |
| WebODM | Lowest | 258.7 |
| WebODM | Highest | 94.8 |
| Python `volume_check.py` | Plane in 0.5 / 1 / 2 m ring | 180.1 / **184.4** / 190.9 |
| `cross_sections.py` | 25 sections at 1 m (plus pile end): average end area / prismoidal | 184.4 / 184.5 |
| `cross_sections.py` | Same at 2 m / 3 m / 5 m interval: AEA | 184.4 / 184.2 / 182.7 |
| `cross_sections.py` | Same at 2 m / 3 m / 5 m interval: prismoidal | 184.3 / 184.4 / 194.4 (5 m misses the dip between the two humps) |
| `cross_sections.py` | Spot-level grid 1 m (218 levels) / 2 m (55 levels) | 184.6 / 183.6 |

**Uncertainty (from `volume_check.py`):** toe moved 0.5 m in → 172.5 m³, 0.5 m out → 193.5 m³; base-level error ±4 m³;
defendable range **168 to 198 m³**. Scale checked to about ±1 % (±3 % in volume).
The base-level error uses the plane's standard error with roughly one independent ground point per square metre of
ring (DSM cells closer than that are not independent). It is an approximation; the toe test is the stronger number.

**Why the methods agree so well:** WebODM Plane, Python and cross-sections all use the same DSM. The summation
method hardly matters (under 1 %). What matters is the base (WebODM uses your clicked points; Python uses a ring of
ground: 3 % apart) and the toe (±6 %).

**Toe matters most — three outlines, same DSM:**

| Outline | Area (m²) | WebODM Plane (m³) | Python 1 m ring (m³) |
|---|---|---|---|
| Tight, on the dark soil only | 158 | about 123 | about 150 |
| Reference, about 1 m outside the dark soil | 218 | 178 | 184 |
| Wide, 2 m outside (touches the sand heap and map edge) | 283 | about 200 (Plane fails at the edge; Triangulate 203) | 203 |

**Conversions (Step 7b):**

| Quantity | Calculation | Result |
|---|---|---|
| Loose | measured | 184.4 m³ |
| Bank (in-situ) | 184.4 ÷ 1.25 | 147.6 m³ |
| Compacted fill | 147.6 × 0.90 | 132.8 m³ |
| Weight | 147.6 × 1.9 t/m³ | about 280 t |
| Tipper loads | 184.4 ÷ 10 m³ | 18.4 → **19 loads** |
| Weight per load | 10 m³ × (1.9 ÷ 1.25) t/m³ | about 15.2 t — check against tipper payload |
| Swell sensitivity | 184.4 ÷ 1.20 and ÷ 1.35 | bank 154 to 137 m³ |
| On the DTM instead of the DSM | same outline and base method | 162.0 m³ (top shaved about 0.76 m) — do not use |

Measurement-book entry: 184.40 m³ loose, remark "bank equivalent 147.60 m³ at swell 0.25 (assumed)". Whether a
stack is paid, and with what void deduction, is decided by the contract — see Step 10 of the guide.

## Pile A — sand heap (warm-up)

Outline `inputs/pileA_sand_outline.geojson`: circle about 6.4 m across (31.4 m²), about 0.8 m high.

| Method | Base | Volume (m³) |
|---|---|---|
| WebODM | Triangulate / Plane / Average | 5.8 / 4.8 / 4.8 |
| WebODM | Lowest / Highest | 9.6 / about 0 |
| Python | Plane in 0.5 / 1 m ring | 4.8 / 4.3 |
| Cross-sections | AEA at 0.5 m interval | 4.3 |
| Toe test | 0.5 m in / out | 4.7 / 2.8 |

**Answer: about 4 to 5 m³, range about 2 to 5 m³.** Hand check: a cone 6 m across and 0.8 m high is
⅓ × π × 3² × 0.8 ≈ 7.5 m³; the real heap is flatter than a cone, so 4 to 5 m³ is sensible. Over 31 m², a base error
of only 5 cm is 1.5 m³ (30 %). Drone volumes suit big stockpiles; a heap this small is quicker to tape.

## Files in this folder

| File | What it is |
|---|---|
| `survey_report_pileB.md` | Filled survey report for Pile B — compare with yours |
| `orthophoto_and_dsm.png` | Corrected orthophoto and DSM, whole site |
| `run1_tilted_dsm.png` | Run 1 without geo.txt: tilted and stretched |
| `pile_location.png` | Where piles A and B are, with reference outlines |
| `photo_gps_check.txt` | Output of `check_photo_gps.py` on the 77 photos |
| `pileA_sand_python_check.*`, `pileB_soil_python_check.*` | `volume_check.py` output and pictures |
| `pileB_cross_sections.png`, `pileB_sections.csv`, `pileB_cross_sections.txt` | Sections, section table (Annexure A), totals |
| `pileB_level_sheet.csv` | Level-book sheet (Annexure B): chainage, offset, base RL, top RL from assumed TBM 100.000 |
| `portfolio_summary.png` | One-page picture for a portfolio or interview |
| `dsm_piles_area.tif` | Full-detail DSM of the pile corner (1 MB) for practising before your own processing |
| `odm_quality_report.pdf` | OpenDroneMap's quality report for run 2 |
| `odm_command.txt` | Exact processing commands |
