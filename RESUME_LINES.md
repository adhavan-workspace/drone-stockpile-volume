# Resume lines, portfolio text and interview script — drone stockpile volume

**Use these only after you have done every step of GUIDE.md yourself and can explain each number.**
Your own numbers may differ a little from these (your toe outline will be your own). Put *your* numbers in.

## Honesty rules (a hiring manager will test these)
- You did **not** fly a drone. Say "from an open drone dataset" or "processed 77 aerial photos". Never "surveyed a site".
- The numbers are agreement between methods, not proven accuracy. Say "cross-checked", not "accurate to 3 %".
- Swell, shrinkage and density are textbook values. Say "assumed" if asked.
- Tools: list only what you actually used (WebODM / OpenDroneMap, Python, and QGIS only if you used it).

## Project title (resume / portfolio)
**Drone photogrammetry stockpile volume and earthwork quantities** — open OpenDroneMap dataset, WebODM, Python

## Bullet sets — pick the set that matches the job

**Quantity surveyor / billing engineer**
- Computed the volume of an excavated-soil stockpile from a drone survey (WebODM, open 77-photo dataset): 184 m³ loose,
  range 168–198 m³; converted to ≈148 m³ in-situ, ≈280 t and 19 tipper loads using swell, shrinkage and density.
- Cross-checked the quantity by cross-sections (average-end-area and prismoidal rule, 1 m interval) and a spot-level
  grid, and prepared a survey report with a measurement-sheet entry and accuracy statement.

**Survey / GIS / drone data analyst**
- Processed 77 aerial photos into a 3 cm orthophoto and 5 cm DSM in WebODM/OpenDroneMap; detected corrupted camera GPS
  heights (logged +106 m vs ≈+22 m actual) that had tilted the model 40° and inflated volume 2.3×, and corrected them.
- Verified model scale against standard concrete pipes (2.46 m measured vs 2.44 m nominal) and built Python tools
  (rasterio, NumPy) for DSM volume, toe-sensitivity uncertainty and cross-sections.

**Planning / site engineer**
- Quantified a spoil heap from drone imagery for disposal planning: 184 m³ loose (≈280 t, 19 tipper loads of 10 m³,
  ≈15 t each), with a stated range and assumptions, using WebODM and Python.

One line, if space is tight:
- Drone-survey stockpile volume (WebODM + Python): 184 m³ loose / ≈148 m³ in-situ, cross-checked by cross-sections;
  caught and fixed a GPS fault that doubled the volume.

## Keywords (for job-portal search)
Photogrammetry, drone survey, UAV, orthomosaic, orthophoto, DSM, DTM, WebODM, OpenDroneMap, stockpile volume,
earthwork quantities, cut and fill, cross-sections, average end area, prismoidal formula, swell factor, bulking,
measurement sheet, survey report, Python, GIS, UTM.

## Portfolio / LinkedIn post (about 80 words)
> I processed 77 open drone photos of a construction site into a 3 cm orthophoto and a 5 cm surface model, then
> measured an excavated-soil heap three ways: WebODM's volume tool, my own Python script, and classic cross-sections.
> They agreed within a few percent (178–184 m³ loose; I adopted 184 m³ ≈ 148 m³ in-situ, 19 tipper loads). The most useful lesson: the camera's GPS
> heights were wrong, which tilted the model 40° and doubled the volume. Checking the GPS before processing, and the
> scale against known objects, is now part of my routine.

Image to attach: `reference_outputs/portfolio_summary.png`.

## 60-second interview answer — "Tell me about this project"
"I took an open drone dataset of a construction site — 77 photos — and processed it in WebODM into an orthophoto and a
surface model. The job was to quantify an excavated-soil heap. I drew the toe, used a fitted ground plane as the base,
and got 184 cubic metres loose. I checked it two other ways: my own Python script and cross-sections by average end
area, which is how we'd record it in a measurement book — all within a few percent. Then I converted it: at 25 %
swell that's about 148 cubic metres in-situ, about 280 tonnes, 19 tipper loads. Two things I learned: the toe line
matters more than the software — half a metre moves the answer 6 % — and the camera GPS heights were wrong. Without
fixing them the model tilted 40 degrees and the heap came out at 430. I'd catch that in a minute now with a GPS
check before processing."

## Follow-up questions to rehearse (answers are in GUIDE.md Step 11 and volume_results.md)
1. Why is a heap "loose" volume and what do you pay on?
2. Where does the uncertainty come from, and how big is each part?
3. How do you know the scale is right without GCPs?
4. Why the DSM and not the DTM?
5. How would you do this on a real site in Tamil Nadu (control, coordinate zone, drone rules, measurement book)?
6. Work out the bank volume, tonnes and loads on the whiteboard from 184 m³.
