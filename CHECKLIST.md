# Checklist — tick each box, and compare with the expected result before moving on

If a result is far from the expected value, stop and fix it before the next step. Commands assume a terminal open in
the kit's `scripts` folder (Windows: type `cmd` in File Explorer's address bar there).

| Done | Step | What you do | Expected result |
|---|---|---|---|
| ☐ | 1 | Check laptop | 8 GB+ RAM, 4+ cores, 15 GB+ free disk |
| ☐ | 2 | Install WebODM, Python, libraries: `python -m pip install -r requirements.txt` | Ends with "Successfully installed …" (or "Requirement already satisfied") |
| ☐ | 3a | Download and unzip the Caliterra photos | 77 photos, IMG_9354.jpg to IMG_9430.jpg, 273 MB |
| ☐ | 3b | `python check_photo_gps.py "<path to images>"` | 77 with GPS; GPS height range 114.1 m; a WARNING |
| ☐ | 3b | Compare first and a late photo | Late photo shows the ground about half the size (not 4–5 times smaller) |
| ☐ | 3b | `python check_photo_gps.py "<path to images>" --write-geo geo.txt --height 400` | geo.txt with 78 lines; identical to `inputs/geo.txt` |
| ☐ | 4 | Process 77 photos + geo.txt in WebODM (dsm, dtm on; dem-resolution 5; orthophoto-resolution 3) | Finishes in 30–90 min; site gently sloping, not tilted |
| ☐ | 4 | Read the report PDF | 77/77 photos; GSD about 1.7 cm; reprojection error about 1 px; about 1.07 ha |
| ☐ | 5 | Measure 5 pipes with the Measure tool (2 points each) | 2.4 to 2.5 m each, average about 2.46 m |
| ☐ | 6 | Draw Pile B toe; read WebODM volume for all 5 bases | Plane about 178, Triangulate about 180, Lowest about 259, Highest about 95 m³ (±10 % with your outline) |
| ☐ | 6 | Export to GeoJSON, rename `my_pileB_outline.geojson` | File saved; area about 200–230 m² |
| ☐ | 7a | `python make_test_cone.py` then `python volume_check.py --dsm test_cone_dsm.tif --polygon test_cone_outline.geojson` | NET volume 418.9 m³ |
| ☐ | 7b | `python volume_check.py --dsm "<path>\dsm.tif" --polygon my_pileB_outline.geojson --swell 0.25 --shrink 0.10 --density 1.9 --truck 10` | Loose about 184 m³; range about 168–198; bank about 148; about 280 t; 19 loads; WebODM difference a few % |
| ☐ | 7b | Swell 0.20 and 0.35 | Bank about 154 and 137 m³ |
| ☐ | 7b | Same command on `dtm.tif` | About 162 m³ (smaller: DTM shaves the top) |
| ☐ | 8 | `python cross_sections.py --dsm "<path>\dsm.tif" --polygon my_pileB_outline.geojson --csv my_sections.csv --plot my_sections.png` | AEA and prismoidal both about 184 m³; CSV opens in Excel |
| ☐ | 8 | Hand check from the CSV (see GUIDE Step 8) | AEA 182.7 m³ and prismoidal 194.3 m³ by hand; `--interval 5` gives the same |
| ☐ | 9 | Repeat Steps 6–8 for Pile A | About 4–5 m³, range about 2–5 m³ |
| ☐ | 9 | Fill `REPORT_TEMPLATE.md` | Compare with `reference_outputs/survey_report_pileB.md` |
| ☐ | 11 | Say the 60-second answer in `RESUME_LINES.md` without notes | Under 70 seconds, every number from your own work |

Stuck? See the Troubleshooting table at the end of GUIDE.md.
