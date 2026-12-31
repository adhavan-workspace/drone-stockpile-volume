# Stockpile volume survey report — Pile B (reference example)

**Project:** Caliterra housing development, Dripping Springs, Texas (OpenDroneMap open dataset, CC0)
**Purpose of this report:** training example. Prepared from open data; no site visit, no ground control.
**Report no. / date:** SVR-B-01 / 29 Dec 2026 (survey photos taken 19 Oct 2014)

## 1. Purpose
Measure the volume of the excavated-soil stockpile next to the trench in the south-west corner of the site,
and convert it to in-situ volume, weight and truck loads for planning its removal.

## 2. Survey data
| Item | Value |
|---|---|
| Date and time of flight | 19 Oct 2014, 13:20 to 13:23 (local) |
| Camera | Canon PowerShot SX260 HS, 4.5 mm lens, 12 MP |
| Number of photos | 77, all used |
| Flying height above ground | about 29 m rising to 51 m (from the photo geometry; the camera GPS logged about a 106 m climb, which was wrong) |
| GSD | about 1.0 to 1.7 cm; processing report average 1.7 cm |
| Ground control points | none |
| Scale check | six concrete pipes measured on the orthophoto: 2.44 to 2.49 m long, median 2.46 m; standard laying length 2.44 m (8 ft). Scale agrees within about 1 %. |
| Software | OpenDroneMap (engine of WebODM); DSM 5 cm, orthophoto 3 cm; camera heights in geo.txt set equal so the photo geometry decides them |
| Coordinate system | WGS 84 / UTM zone 14N (EPSG:32614). Absolute elevations are not reliable (no control). |

## 3. Method
1. Photos processed into an orthophoto (3 cm) and a DSM (5 cm).
2. Pile toe digitised about 1 m outside the dark excavated soil, where the ground becomes flat. Outline area 218.3 m².
3. Base: plane fitted through the DSM in a 1 m ring around the toe (25,526 cells; ground roughness ±0.15 m;
   plane slope 2.2 %).
4. Volume summed over all 5 cm cells inside the toe.
5. Checks: WebODM's own volume tool (Plane and Triangulate bases) on the same outline; cross-sections at
   1 m interval (average end area and prismoidal); 1 m spot-level grid.

## 4. Results
| Quantity | Value | How obtained |
|---|---|---|
| Loose (stockpile) volume | **184 m³** | DSM, plane base |
| Check: WebODM Plane / Triangulate | 178 / 179 m³ | WebODM measure tool |
| Check: cross-sections, average end area / prismoidal | 184.4 / 184.5 m³ | 25 sections, 1 m apart plus pile end |
| Check: 1 m spot-level grid | 184.6 m³ | 218 levels |
| Likely range | 168 to 198 m³ | toe moved ±0.5 m, plus base error ±4 m³ |
| Swell factor used | 0.25 | textbook value for common earth; not tested |
| In-situ (bank) volume | 148 m³ | 184.4 ÷ 1.25 |
| Compacted fill volume | 133 m³ | 147.6 × (1 − 0.10) |
| Weight | about 280 t | 147.6 × 1.9 t/m³ (textbook bank density) |
| Truck loads | 19 | 184.4 ÷ 10 m³ loose per load, rounded up; about 15 t per load at loose density 1.52 t/m³ — check payload |

**Reported quantity: 184 m³ loose (range 168 to 198 m³), equal to about 148 m³ in-situ (137 to 154 m³ for swell 0.20 to 0.35).**

## 5. Accuracy statement
- No ground control. Horizontal and vertical positions are only as good as consumer camera GPS (several metres).
  Absolute levels must not be used.
- Scale was checked against standard pipes (inferred size, not tape-measured): about ±1 % in length, ±3 % in volume.
- A small leftover tilt of the model, if any, has almost no effect on volume (under 0.1 % for 2°).
- The largest uncertainty is the toe: moving the outline 0.5 m changes the volume by about 6 %.
- Sanity check: the heap's steepest 10 % of slopes are above 36°, close to the angle of repose of loose soil
  (about 30–37°), so the surface model looks physically right.
- The base is a plane through the ground around the heap. The original ground under the heap was not surveyed;
  on a real job, initial levels taken before stacking (or before digging) remove this assumption.
- Ground around the pile is rough (±0.15 m), so the base level is the next largest uncertainty.
- The swell factor and density are typical values, not tested. A field density test (core cutter or sand
  replacement) would replace them.
- The survey shows the pile on 19 Oct 2014 only.

## 6. Measurement-book entry
| Date | Item no. | Description of work | No. | L (m) | B (m) | D (m) | Qty (m³) | Remarks |
|---|---|---|---|---|---|---|---|---|
| 19.10.2014 (survey) | 1 (training) | Excavated earth in stack beside trench, south-west corner; drone survey, toe outline 218.3 m², base plane in 1 m ring; cross-sections at 1 m, see Annexure A (`pileB_sections.csv`) and Annexure B (`pileB_level_sheet.csv`) | 1 | — | — | — | 184.40 | Loose (computed; range 168 to 198). Bank equivalent 147.60 m³ at swell 0.25 (textbook, not tested). No joint measurement (training example). |

Annexure B RLs are referred to an assumed TBM of 100.000 m (the base plane at the pile centre), because the survey has no
tie to a benchmark.

## 7. Attachments (in this folder)
- `pile_location.png` — orthophoto with pile outline
- `pileB_soil_python_check.png` — DSM and height-above-base map
- `pileB_cross_sections.png`, `pileB_sections.csv` (Annexure A), `pileB_level_sheet.csv` (Annexure B)
- `odm_quality_report.pdf` — processing quality report
