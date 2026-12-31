# Stockpile volume survey report — template

Copy this file, fill every [square bracket], delete the hints in *italics*.
A filled example is in `reference_outputs/survey_report_pileB.md`.

---

**Project:** [project / site name]
**Client / contractor:** [name]
**Report no. / date:** [SVR-001] / [date of report]
**Prepared by:** [your name, qualification]  **Checked by:** [name]

## 1. Purpose
[Measure the volume of the excavated soil stockpile at (location) for (disposal quantity / payment check /
fill planning).]

## 2. Survey data
| Item | Value |
|---|---|
| Date and time of flight | [ ] |
| Drone / camera | [ ] |
| Number of photos | [ ] |
| Flying height above ground | [ ] m |
| Average GSD | [ ] cm |
| Ground control points | [number, how measured — or "none"] |
| Check distance / scale check | [what was measured and the result] |
| Software | [WebODM version], processing options [ ] |
| Coordinate system | [e.g. WGS 84 / UTM zone 44N for Tamil Nadu (EPSG:32644)] |

## 3. Method
1. Photos processed into orthophoto and DSM ([resolution] cm).
2. Pile toe digitised on the orthophoto, checked against the DSM. Outline area [ ] m².
3. Base surface: [plane fitted to the ground around the toe / triangulated from the toe points / design level].
4. Volume = Σ (DSM height − base height) × cell area, inside the toe outline.
5. Checked by [cross-sections at [ ] m interval (average end area and prismoidal) / independent software].

## 4. Results
| Quantity | Value | How obtained |
|---|---|---|
| Loose (stockpile) volume | [ ] m³ | measured |
| Likely range | [ ] to [ ] m³ | toe moved ±0.5 m and base error |
| Swell factor used | [ ] | [field test / handbook / contract] |
| In-situ (bank) volume | [ ] m³ | loose ÷ (1 + swell) |
| Compacted fill volume | [ ] m³ | bank × (1 − shrinkage [ ]) |
| Weight | [ ] t | bank × [ ] t/m³ |
| Truck loads | [ ] | loose ÷ [ ] m³ per load |

## 5. Accuracy statement
*Say plainly what limits the number: control (GCPs or none), scale check, ground roughness around the pile,
how sharp the toe was, vegetation or water on the pile, date of survey (stockpiles change daily).*

[ ]

## 6. Measurement-book entry
*Same columns as a CPWD/PWD measurement book. An irregular heap has no single L × B × D, so the quantity is carried
from the cross-section sheet, which is attached as an annexure and referred to in the description.*

| Date | Item no. (agreement) | Description of work | No. | L (m) | B (m) | D (m) | Qty (m³) | Remarks |
|---|---|---|---|---|---|---|---|---|
| [ ] | [ ] | [Excavated earth in stack at ..., measured by drone survey, cross-sections at [ ] m, see Annexure A (section table) and B (level sheet)] | 1 | — | — | — | [ ] | [Loose. Bank equivalent [ ] m³ at swell [ ] ([source]). Joint measurement with [contractor] on [date].] |

Annexure A: section table (chainage, area, mean area, interval, volume) from `cross_sections.py --csv`.
Annexure B: level sheet (chainage, offset, base RL, top RL) from `cross_sections.py --level-sheet`, RLs referred to
[the project TBM / an assumed TBM of 100.000 m].

*Payment terms come from the contract. Many contracts pay excavation on in-situ (bank) quantities from
levels taken before and after digging. Where a stack is measured instead, the contract and the specification
it refers to (for example CPWD specifications or IS 1200 Part 1) decide whether a deduction for voids applies and
how much. Look up and quote the clause you used; do not assume one.*

## 7. Attachments
- Orthophoto with pile outline
- Height-above-base map
- Cross-sections, section table (Annexure A) and level sheet (Annexure B)
- Processing quality report
