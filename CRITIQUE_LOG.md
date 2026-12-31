# Critique log

Each round reviews the kit the way a senior earthwork/survey engineer (and a tough interviewer) in India would,
writes down what is wrong, fixes it, then improves it. Repeated until a round finds nothing significant.

## Round 1 — 29 Dec 2026

Reviewer stance: "You gave me 180 m³ of a spoil heap. Can I pay a contractor on that number? Can you defend it?"

| # | Issue found | Severity | Fix |
|---|---|---|---|
| 1 | **Loose vs in-situ volume ignored.** A spoil heap is *loose* (bulked) soil. Earthwork is normally paid on the in-situ ("bank") volume of the excavation, or the compacted volume of fill. Reporting 180 m³ without saying "loose" invites a 20–30 % overpayment. | Critical | Added the bank/loose/compacted conversion with swell and shrinkage factors to the script, results and guide; reported all three volumes. |
| 2 | **No check of model scale.** Without GCPs, scale comes from consumer GPS (camera position residuals 9–13 m). A 3 % scale error is a 9 % volume error. Nothing in the kit tested scale. While checking, found that the first (tilted) model was also **stretched 27 %** (3D similarity fit between the two runs: scale 1.266, tilt 40.0°, fit 1 cm): the same heap measures **430 m³** there, 2.3 times the corrected value. | Critical | Measured six concrete pipes from the orthophoto: 2.44–2.49 m long (median 2.46 m), length-to-diameter about 1.9, which matches a standard 42-inch reinforced concrete pipe of 8 ft (2.44 m) laying length. So the corrected model's scale looks right to about 1 % (±3 % on volume). In the stretched model the same pipes would be 3.1 m, not a standard size. Added as a guide step, with the caveat that the pipe size is inferred, not tape-measured. |
| 3 | **"Second way" was not very independent.** Both methods summed the same DSM grid with a plane base. A surveyor would check with **cross-sections** (average end area / prismoidal), which is also how Indian measurement books record earthwork. | High | New `scripts/cross_sections.py`: cuts sections every 1 m across the heap, plots them, and computes volume by average-end-area and Simpson's (prismoidal) rule, plus a 1 m spot-level grid like a dumpy-level survey. |
| 4 | **Uncertainty statement was crude.** "Worst-case base error = spread × area" is not how you would defend a range. The biggest real driver (where the toe is drawn) was only shown in a side table. | High | Script now reports a toe-sensitivity test (outline moved −0.5 / +0.5 m) and the plane's own standard error; results give a defendable range. |
| 5 | **Tonnage numbers were loose.** Used 1.5–1.8 t/m³ against a loose volume; that range is closer to in-situ soil. Mixing loose volume with bank density double-counts. | High | Tonnage now computed as bank volume × bank density (typical 1.7–1.9 t/m³, to be confirmed by a field density test); truck loads computed from loose volume ÷ body capacity, as sites in India count loads. |
| 6 | **No deliverable a client would accept.** Consultants hand over a stockpile survey report / measurement sheet, not a terminal print-out. | High | Added `REPORT_TEMPLATE.md` and a filled reference report (`reference_outputs/survey_report_pileB.md`) with method statement, accuracy statement and measurement-sheet table. |
| 7 | **Step 4a makes him process for 45–90 min just to see a mistake.** Expensive on a laptop; the lesson can be found in 1 minute from the photo data. | Medium | Added `scripts/check_photo_gps.py` (pre-processing QA: lists each photo's GPS height and flags drift). Step 4a is now "spot it before you process"; the full tilted run is optional. |
| 8 | **GSD and geo.txt explanation wrong.** Guide said the flight was level and the GPS height simply drifted. Looking at the photos, the camera really did climb: later photos cover about twice the ground, and the corrected reconstruction puts the camera about 29 m above ground at the start and 51 m at the end. The GPS logged about +106 m from first to last photo (range 114 m), about 5 times the real climb. geo.txt is therefore not "the truth": it tells the software not to trust GPS heights, and the photo geometry decides the camera heights. | Medium | Rewrote the explanation; GSD now explained as varying through the flight (about 1.0 to 1.7 cm; the report gives 1.7 cm) with the hand calculation; residual tilt explained as harmless for volume (a 2° tilt changes volume by under 0.1 %), stretch explained as harmful (checked with the pipes). |
| 9 | **Indian context missing.** Dataset is from Texas; interviewer will ask how it maps to Indian practice (UTM zone for Tamil Nadu, IS 1200 measurement, measurement book). | Medium | Added an "Indian practice" section: UTM 44N for Namakkal, measurement-book entry format, where IS 1200 Part 1 / the contract decide void deductions. |
| 10 | **geo.txt name rule not stated.** WebODM only accepts the file if it is named exactly `geo.txt`. | Low | Stated in the guide. |
| 11 | **Resume bullets over-claimed.** "Verified within 3 %" implies accuracy; the two methods share one DSM, so it is agreement, not accuracy. | Medium | Reworded: "cross-checked by three methods"; accuracy statement kept separate. |
| 12 | **Pile A (5 m³) results were noisy** (4.3 to 5.8 m³, ±30 %) with no explanation of minimum measurable pile. | Low | Explained: with ±0.05–0.1 m base noise over 31 m², the error is ±1.5–3 m³; drones suit big stockpiles, small heaps are better taped. |

## Round 2 — 29 Dec 2026

Reviewer stance: "Read it all again, as the interviewer who has your report in one hand and your measurement book in the other."

| # | Issue found | Severity | Fix |
|---|---|---|---|
| 1 | **Inconsistent adopted quantity.** Headline said 180 m³, but bank volume, tonnes and loads were worked from 184.4 m³ (180 ÷ 1.25 is 144, not 148). An auditor would catch this in a minute. | High | Adopted one value everywhere: 184 m³ loose (Python ring-base method, documented), range 168–198 m³; WebODM and cross-sections listed as checks. README, results, report and guide aligned. |
| 2 | **Truck loads counted by volume only.** Tippers are limited by weight too. | Medium | Added loose density (1.9 ÷ 1.25 ≈ 1.52 t/m³) and weight per 10 m³ load (about 15 t) with a payload check. |
| 3 | **WebODM steps described a menu that doesn't exist.** The measure tool has no "area" or "linear" option; the number of points decides (2 = length, 3+ = area). | Medium | Rewrote Steps 5 and 6 to match the tool (checked against WebODM's source). |
| 4 | **"Don't use the DTM" was asserted, not shown.** | Medium | Ran it: on the DTM the heap drops to 162 m³ and its top is 0.76 m lower (filter shaves it). Added as an experiment and interview answer. |
| 5 | **Swell factor treated as known.** The soil type is unknown (dark soil with stones). | Medium | Added swell sensitivity: bank volume 154 to 137 m³ for swell 0.20 to 0.35; report quotes the range. |
| 6 | **Base-error method undocumented.** The plane standard error assumes about one independent ground point per m² of ring. | Low | Explained in results; toe test kept as the main uncertainty. |
| 7 | **Photo comparison overstated** ("2 times smaller"). | Low | Reworded to "roughly half the size", pointing at objects to compare. |
| 8 | **Resume bullets** written for the first version (one method, "within 3 %"). | Medium | Rewritten for the final kit (three methods, conversions, GPS fault and scale check) — see the final report. |

## Round 3 — 29 Dec 2026

Reviewer stance: "Pretend to be Adhavan on a fresh laptop. Run every command in the guide, in order, and see what breaks."

Clean-room test: new Python environment, `pip install -r requirements.txt`, then every command in Steps 3b to 8 run in
order. All ran first time and reproduced the reference numbers (geo.txt identical; cone 418.9 m³; Pile B 184.4 m³,
range 168–198, bank 147.6 m³; cross-sections 184.3/184.4 m³; 2 m grid 183.6 m³; practice DSM 184.5 m³).

| # | Issue found | Severity | Fix |
|---|---|---|---|
| 1 | **WebODM's export file name and contents not explained.** It downloads as `measurement.geojson`, and "Export Measurements" can put several polygons in one file; the script silently used the first. | Medium | Guide tells him to rename the file. Script now warns when a file holds more than one polygon, and prints WebODM's own volume from the exported file with the % difference — the comparison is automatic. |
| 2 | **Climb figure varied** between documents (+107, 114, 106 m). | Low | Standardised: GPS heights span 114 m; first to last photo about +106 m; real climb about +22 m. |
| 3 | **No help seeing the toe** on the orthophoto alone. | Low | Added a tip: toggle the Surface Model layer while drawing. |

Nothing significant left after round 3: remaining limits (no GCPs, inferred pipe size, assumed swell and density) are
properties of the open dataset, and the kit states them in the guide, results and report rather than hiding them.

## What is still not checked
- The WebODM app screens themselves were not run here; button names come from WebODM's source code. The volume numbers
  labelled "WebODM" come from WebODM's own volume function run on the same DSM.
- Pipe size is inferred (length 2.46 m, length-to-diameter about 1.9 = standard 42-inch, 8 ft pipe), not tape-measured.

## Round 4 — 29 Dec 2026 (second review series)

Reviewer stance: **a hiring manager for survey, GIS, QS and site roles**, with the resume in one hand and 30 seconds to spare.

| # | Issue found | Severity | Fix |
|---|---|---|---|
| 1 | **No resume text in the kit.** Bullets existed only in a chat message, so they would be lost or rewritten from memory. | High | New `RESUME_LINES.md`: bullet sets for QS/billing, survey/GIS and planning/site roles, a one-line version, keywords, a portfolio post and a 60-second interview answer. |
| 2 | **Over-claim risk.** Earlier bullets ("measured a stockpile from 77 drone photos") could read as if he flew the drone; "within 3 %" reads as accuracy. | High | Honesty rules at the top of `RESUME_LINES.md`: "open drone dataset", "cross-checked", "assumed factors", list only tools actually used. Every bullet rewritten to match. |
| 3 | **Nothing a recruiter can take in at a glance.** The best evidence was spread over a 300-line guide and several files. | Medium | New one-page `reference_outputs/portfolio_summary.png`: orthophoto with toe, height map, section areas, and the key numbers (volume, range, in-situ, tonnes, loads, scale check, GPS fault). Linked from README. |
| 4 | **No business story.** Hiring managers ask "why a drone?". The kit's own data answers it: a 2 m level grid (55 readings) is within 0.5 % — so the drone's value is safety, speed and a complete record, not better arithmetic. | Medium | Put into the 60-second answer and interview questions. |
| 5 | **Interview drill missing.** The guide's interview section had answers but no list of the follow-ups to rehearse. | Low | Six follow-up questions listed in `RESUME_LINES.md`, each pointing to where the answer is. |

## Round 5 — 29 Dec 2026

Reviewer stance: **Adhavan on his own Windows laptop, following the guide cold**, with nobody to ask. Every command
was re-run from a folder whose name contains spaces, from a different working folder, and with wrong inputs on purpose.

| # | Issue found | Severity | Fix |
|---|---|---|---|
| 1 | **Bug: cross-sections dropped the last strip.** When the pile length was not a whole number of intervals, the piece between the last section and the pile end was ignored. At 1 m it cost 0.1 m³ (unnoticed); at 3 m it gave 178.8 instead of 184.2 m³, and at 5 m 169.5 instead of 182.7. | High | A final section is now taken at the pile end; average-end-area uses the real (shorter) last gap; Simpson is used on the equally spaced part and AEA on the leftover. Now 1, 2 and 3 m all give 184 m³. Reference CSV, plot and results regenerated. |
| 2 | **Python errors were raw tracebacks** (missing file, wrong file type, empty folder). A beginner would stop there. | Medium | Plain messages for: missing DSM/outline, a file that is not a GeoTIFF/GeoJSON, a folder with no photos, a folder that does not exist. |
| 3 | **Windows traps not covered:** `python` opening the Microsoft Store, paths with spaces, where to unzip WebODM's assets, WebODM showing imperial units. | Medium | Guide: use `py` if needed, quote paths (Shift + right-click → Copy as path), unzip assets to a `results` folder and point the scripts at it, switch WebODM units to metric. Recommended Python 3.11/3.12. |
| 4 | **No way to tell if a step went right** until the very end. | Medium | New `CHECKLIST.md`: one row per step with the exact result to expect (e.g. 77 photos, GPS range 114.1 m, cone 418.9 m³, Pile B about 184 m³). |
| 5 | **No hand calculation.** Interviewers often ask for average-end-area on paper; the kit only had script output. | Medium | Guide Step 8 now has a worked 5 m hand calculation from the section table (AEA 182.7 m³, prismoidal 194.3 m³) and the lesson that a coarse interval misses the shape of a two-humped heap. |

## Round 6 — 29 Dec 2026

Reviewer stance: **a senior survey and earthwork engineer in Tamil Nadu** checking accuracy, volumes, conversions and the
measurement-book output against Indian site practice.

| # | Issue found | Severity | Fix |
|---|---|---|---|
| 1 | **Measurement sheet did not look like a measurement book.** CPWD/PWD books use Date, Item no., Description, No., L, B, D, Quantity, Remarks; an irregular stack is carried from an attached cross-section sheet. | High | Template and reference report now use those columns, with the quantity referred to Annexure A (section table) and Annexure B (level sheet). |
| 2 | **No level book.** Engineers check sections from RLs at chainage and offset, not from a chart. | High | `cross_sections.py --level-sheet` writes chainage, offset (every 1 m), base RL, top RL and height, from an assumed TBM of 100.000 m (stated, since there is no benchmark). Reference sheet: 214 levels for Pile B. |
| 3 | **No physical sanity check on the surface model.** | Medium | `volume_check.py` now reports pile side slopes. Pile B: median 25°, steepest 10 % above 36° — matches the angle of repose of loose soil (about 30–37°). It warns above 45°. |
| 4 | **Indian site practice thin:** no joint initial/final levels, no soil class, no lead and lift. | Medium | Step 10 adds joint levels (and that before/after DSMs give cut volume with no swell factor), soil class, lead and lift, and the level sheet. Kept general where the exact clause depends on the contract. |
| 5 | **Base-surface assumption not stated in the report.** The original ground under the heap was never surveyed. | Medium | Added to the accuracy statement, with the fix (initial levels before stacking or digging). |
| 6 | **Possible cross-check not available:** the trench the soil came from runs off the edge of the map, so trench volume × swell cannot be compared with the heap. | Low | Stated as a limit of the dataset; suggested as the check to make on a real job. |

Nothing significant left after round 6. The kit's remaining limits are those of the open dataset (no GCPs, no initial
levels, inferred pipe size, untested soil factors) and are stated wherever the numbers appear.

