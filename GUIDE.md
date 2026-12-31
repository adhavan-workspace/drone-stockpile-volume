# Drone survey: stockpile volume with WebODM — step-by-step guide

**Who this is for:** anyone working through it on their own laptop.

**The site job you are copying:** a contractor has dug a trench and heaped the soil beside it. The site engineer
needs to know: *how much soil is in the heap, how much is that in-situ, how many tonnes, how many tipper loads to
remove it — and how sure are we?* Traditionally this is done with an auto level, staff and cross-sections. Here you
do it from 77 aerial photos, check it three ways, and write it up as a survey report.

**What you will make:**
1. an **orthophoto** (a map-accurate aerial photo) and a **DSM** (height map) of the site;
2. the **volume** of an excavated-soil heap, worked out by WebODM, by a Python script, and by cross-sections;
3. the **in-situ volume, tonnes and truck loads**, with an honest **± range**;
4. a one-page **survey report** with a measurement-sheet entry.

**Time:** about one day the first time. The computer does about an hour of it.

Do every step yourself. Only open `reference_outputs/` to check your answers. Tick off `CHECKLIST.md` as you go: it
lists the result you should see after every step.

---

## Step 0. Words you must be able to explain (15 minutes)

| Word | Plain meaning | Why it matters here |
|---|---|---|
| **Photogrammetry** | Measuring 3D shape from overlapping photos. The software finds the same point in many photos and works out where it is in 3D. | One short flight replaces hours of levelling on a heap. |
| **Orthophoto** | An aerial photo corrected so every pixel is in its true map position. | Used to draw the pile outline and to measure lengths. |
| **DSM** (Digital Surface Model) | A grid where every cell holds the height of the top surface: ground, pile, pipes, trees. | Volume = (DSM height − base height) × cell area, added up. |
| **DTM** (Digital Terrain Model) | Like a DSM but with trees, buildings and vehicles filtered out. | For bare-ground levels. Not for piles: the filter can shave the pile top. |
| **GSD** (Ground Sampling Distance) | How much ground one photo pixel covers. GSD = flying height × pixel size ÷ focal length. | Sets the finest detail you can measure. |
| **GCP** (Ground Control Point) | A target on the ground whose position was measured with DGPS / total station. | Fixes the model's true position, height and **scale**. This dataset has none. |
| **Toe** | The line where the pile meets the ground. | Where you draw it is the biggest single source of volume error. |
| **Base surface** | The imagined ground surface under the pile. | Second biggest source of error. |
| **Loose / bank / compacted volume** | The same soil takes different volumes: in the ground (bank, in-situ), dug and heaped (loose, bigger), rolled into fill (compacted, smaller). | A heap is loose. Payment and fill planning usually need bank or compacted. |
| **Swell (bulking) factor** | How much bigger soil gets when dug. Loose = bank × (1 + swell). | Typical: sand 0.10–0.15, common earth about 0.25, clay 0.30–0.40, blasted rock 0.50–0.65. |
| **Shrinkage** | How much smaller bank soil gets when compacted. Compacted = bank × (1 − shrink). | Typical common earth about 0.10. |

---

## Step 1. Check your laptop

| | Minimum that works for this kit | Comfortable |
|---|---|---|
| RAM | 8 GB (close other programs) | 16 GB |
| CPU | 4 cores (any i5 / Ryzen 5 from the last 6 years) | 6 to 8 cores |
| Free disk | 15 GB (WebODM about 6 GB + photos 0.3 GB + results about 3 GB) | 50 GB+ |
| Graphics card | Not needed | — |
| OS | Windows 10/11, macOS, or Linux (64-bit) | — |

WebODM's own documentation gives roughly 4 GB of RAM for about 40 photos and 16 GB for about 250 photos, and
asks for 16 GB and 100 GB free disk for general use. Our 77 photos sit in between. The same job took **28 minutes on
a 4-core, 16 GB cloud computer**; on a 4-core laptop with 8 GB expect 45 to 90 minutes.

Windows: press `Ctrl + Shift + Esc` → **Performance** tab to see cores and memory.

---

## Step 2. Install the free tools

1. **WebODM**: download the free installer from **webodm.org/download**. Official installers are free; a site
   that asks you to pay is not the official one. (Alternative: Git + Docker Desktop with at least 6 GB RAM given to
   Docker, then `git clone https://github.com/OpenDroneMap/WebODM`, `./webodm.sh start`, open http://localhost:8000.)
2. **Python 3.11 or 3.12** from python.org (tick "Add Python to PATH" on Windows). If typing `python` opens the
   Microsoft Store instead, use `py` in place of `python` in every command below.
3. **QGIS** (optional, qgis.org) for nicer maps. You may have it from the GIS kit (04-qgis).

Then open a terminal in this kit's `scripts` folder (Windows: in File Explorer type `cmd` in the address bar)
and install the Python libraries once:

```
python -m pip install -r requirements.txt
```

**Paths:** whenever a folder name has a space in it, put the whole path in double quotes, e.g.
`"C:\Users\Adhavan\Downloads\odm_data_caliterra-master\images"`. Easiest way to get a path on Windows: Shift +
right-click the folder or file → **Copy as path** (it comes with quotes).

---

## Step 3. Get the photos and check them before processing

### 3a. Download (273 MB)
OpenDroneMap's free sample dataset **"Caliterra"**: 77 photos of a housing-development site in Dripping Springs,
Texas, 19 October 2014, Canon PowerShot SX260 HS (12 MP, 4.5 mm lens). Licence **CC0** (public domain), photos by
Dennis Baldwin. Credit it anyway: "Caliterra dataset, OpenDroneMap / Dennis Baldwin (CC0)".

1. Open **github.com/OpenDroneMap/odm_data_caliterra** → green **Code** button → **Download ZIP**.
2. Unzip. The `images` folder holds `IMG_9354.jpg` to `IMG_9430.jpg`: **77 photos**.

### 3b. One-minute GPS check (do this on every job)
```
python check_photo_gps.py "C:\path\to\odm_data_caliterra\images"
```
It lists each photo's time, position and GPS height, then a summary. You will see:
`GPS height ... range 114.1 m` and a **WARNING**.

Is that a real climb or a GPS error? Open the **first** photo (IMG_9354) and a **late** one (IMG_9425) side by side.
The ground in the late photo looks roughly **half** the size (compare the white precast units and pipes), so the
drone did climb, roughly doubling its height.
But if the GPS were right (about +106 m from a start of about 30 m above ground), the ground would look about
**4 to 5 times** smaller. So the GPS heights are badly wrong. Processing with them will tilt **and stretch** the model.

Make the fix file:
```
python check_photo_gps.py "C:\path\to\images" --write-geo geo.txt --height 400
```
This `geo.txt` keeps each photo's latitude/longitude and gives every photo the same height (400 is just a
convenient number). It tells WebODM "don't trust these heights"; the photos' own geometry then decides how high each
camera was. Compare your file with `inputs/geo.txt` — they should be identical. **The file must be named exactly
`geo.txt`**, or WebODM ignores it.

---

## Step 4. Process in WebODM

1. **Add Project** → name it `Caliterra volume`.
2. **Select Images and GCP** → select all 77 photos **and** `geo.txt`.
3. Click **Edit** next to the options and set: `dsm` **on**, `dtm` **on**, `dem-resolution` **5**,
   `orthophoto-resolution` **3**. Leave the rest at default.
4. **Start Processing**. Keep the charger in and stop the laptop from sleeping.
5. When done: open the map, turn on **Orthophoto** and **Surface Model**, and the **3D view**. The site should look
   like a gently sloping site (compare `reference_outputs/orthophoto_and_dsm.png`).
6. Download **Report** (PDF) and **All Assets** (zip), and unzip the assets into a folder called `results`. From the zip you need `odm_orthophoto/odm_orthophoto.tif`
   and `odm_dem/dsm.tif`.

From the report, write down: photos used (77/77), average GSD (about 1.7 cm), mean reprojection error (about 1 pixel;
under about 1.5 is fine), area (about 1.07 ha).

**Check the GSD by hand** (interviewers like this): the SX260's pixel is about 1.54 µm (6.17 mm sensor ÷ 4000 pixels).
At about 51 m above ground: 51 m × 0.00154 mm ÷ 4.5 mm ≈ **1.7 cm**. Early photos, taken lower (about 29 m), are
about 1.0 cm.

**Optional (only if you have a spare hour):** process the 77 photos again *without* geo.txt and look at
`reference_outputs/run1_tilted_dsm.png`. The site comes out tilted 40° and stretched 27 %, and the same soil heap
measures **430 m³ instead of 184 m³**. Seeing this once makes the lesson stick.

---

## Step 5. Check the scale before trusting any volume

Without GCPs, the model's scale comes only from the camera GPS, which you already know is poor. A 1 % error in
length is a 3 % error in volume. On a real job you would tape a distance on site, or use GCPs. Here, use objects
of known size: the **concrete pipes** stacked on site.

1. In WebODM's map, click **Measure** (ruler icon) → **Create a new measurement**. Click **two** points (two points
   give a length; three or more give an area), then **Finish measurement**.
2. Measure the length of 5 pipes that are lying on their own or at the end of a row (start of the pale pipe body
   to the other end).
3. Average them.

Reference: six pipes measure **2.44 to 2.49 m** (average 2.46 m). Their length-to-diameter ratio (about 1.9) matches a
standard reinforced concrete pipe of 42-inch bore with an 8 ft (**2.44 m**) laying length. So scale is right to about
1 %. (In the stretched model without geo.txt the same pipes are about 3.1 m long in 3D, which is not a standard pipe.)
Be honest in the report: the pipe size is inferred from the photos, not tape-measured.

---

## Step 6. Measure the volume in WebODM (method 1)

1. Open `reference_outputs/pile_location.png` to find the two piles in the south-west corner:
   **Pile A** (small round sand heap, warm-up) and **Pile B** (dark excavated soil beside the trench, main exercise).
2. **Measure** → **Create a new measurement**.
3. Click 15 to 25 points along the **toe** (three or more points make an area). Tip: switch on the **Surface Model**
   layer and switch it off again while drawing; the colour change shows where the ground starts to rise. The toe is where the ground becomes flat, not the edge of the dark colour;
   on Pile B that is about 1 m outside the dark soil. Stay on flat ground. **Finish measurement**.
4. WebODM shows **Area** and **Volume** (if it shows feet or acres, switch the units to metric first). Under **Base surface**, try all five: **Triangulate**, **Plane**,
   **Average**, **Highest**, **Lowest**. Write each down.
5. **Export to GeoJSON**. The browser saves it as `measurement.geojson`; rename it `my_pileB_outline.geojson`
   (and `my_pileA_outline.geojson` for Pile A). The file also stores WebODM's volume and the base you picked last,
   and the Python script in Step 7 prints the difference for you.

What the bases mean: *Triangulate* joins your clicked points into triangles; *Plane* fits one tilted plane through
them; *Average* is a flat level at their average height; *Lowest* / *Highest* are flat levels at your lowest / highest
point (these over- and under-count on purpose — see the test cone in Step 7).

---

## Step 7. Check it with Python (method 2) and convert to site quantities

### 7a. Prove the script on a pile of known volume (5 minutes)
```
python make_test_cone.py
python volume_check.py --dsm test_cone_dsm.tif --polygon test_cone_outline.geojson
```
The cone is 10 m radius, 4 m high: ⅓ × π × 10² × 4 = **418.9 m³**. The script should print `NET volume ... 418.9`.

### 7b. Run it on Pile B with conversions
Put your outline in the `scripts` folder and point the script at the DSM inside your `results` folder:
```
python volume_check.py --dsm "C:\path\to\results\odm_dem\dsm.tif" --polygon my_pileB_outline.geojson --swell 0.25 --shrink 0.10 --density 1.9 --truck 10 --plot my_pileB_check.png
```
(The commands below write `dsm.tif` for short; always give the full path in quotes.)
(Not processed yet? Practise with the kit's small DSM:
`python volume_check.py --dsm ../reference_outputs/dsm_piles_area.tif --polygon ../inputs/pileB_soil_outline.geojson --swell 0.25`.)

How the script differs from WebODM: WebODM builds the base from only the 15–25 points you clicked; the script fits a
plane through **every DSM cell in a 1 m ring outside your outline** (about 25,000 cells). Read the output:
- **NET volume = LOOSE volume**: the heap as it stands.
- **Toe test**: volume with your outline moved 0.5 m in and out. This is your biggest uncertainty.
- **Defendable range**: toe test plus base error. Quote this, not just one number.
- **BANK volume** = loose ÷ (1 + swell). **COMPACTED** = bank × (1 − shrink). **Weight** = bank × density.
  **Truck loads** = loose ÷ body volume (tippers are filled loose).
- **Pile side slopes**: a sanity check. Loose soil cannot stand much steeper than its angle of repose (about 30–37°).
  Pile B's steepest 10 % are above 36°: believable. Slopes of 50° or more would mean noise or objects in the outline.

The factors 0.25 / 0.10 / 1.9 t/m³ are textbook values for common earth. On a real job get them from a field density
test (core cutter or sand replacement) and the contract. Change `--truck` to your tipper's body volume.

Two checks a site engineer always makes:
- **Swell sensitivity.** We don't know this soil's type. Re-run with `--swell 0.20` and `--swell 0.35`: the in-situ
  volume moves from about 154 to 137 m³. Say which factor you used and why.
- **Truck payload.** A load is limited by volume *and* weight. Loose density = bank density ÷ (1 + swell)
  = 1.9 ÷ 1.25 ≈ 1.52 t/m³, so a 10 m³ load weighs about 15 t. Check that against the tipper's permitted payload;
  if it is less, the number of loads goes up.

One more experiment: run the script on `dtm.tif` instead of `dsm.tif`. Pile B drops to about 162 m³ and its top is
about 0.75 m lower, because the terrain filter treats the top of the heap as an "object" and shaves it. That is why
stockpiles are measured on the DSM.

---

## Step 8. Check it the surveyor's way (method 3): cross-sections

```
python cross_sections.py --dsm dsm.tif --polygon my_pileB_outline.geojson --csv my_sections.csv --plot my_sections.png
```
This cuts sections across the heap every 1 m, works out the area of each, and adds them up by the
**average-end-area rule** and the **prismoidal (Simpson's) rule** — exactly as you would from levels taken with an auto
level. It also does a 1 m **spot-level grid**. Open `my_sections.csv` in Excel: it is a section table you could
paste into a measurement book.

Try `--grid 2`: a 2 m grid (only about 55 levels) still lands within about 0.5 % of the full answer. The drone's
advantage is not better arithmetic; it is speed, safety (nobody climbs the heap) and a complete record.

**Do one by hand (interviewers ask for this).** Use five sections 5 m apart from `reference_outputs/pileB_sections.csv`,
plus the pile end at 23.53 m (area about 0):

| Chainage (m) | 0 | 5 | 10 | 15 | 20 | 23.53 |
|---|---|---|---|---|---|---|
| Area (m²) | 0 | 10.85 | 9.74 | 9.58 | 7.46 | 0 |

- Average end area: 5 × (0 + 10.85)/2 + 5 × (10.85 + 9.74)/2 + 5 × (9.74 + 9.58)/2 + 5 × (9.58 + 7.46)/2
  + 3.53 × (7.46 + 0)/2 = 27.1 + 51.5 + 48.3 + 42.6 + 13.2 = **182.7 m³** (1 % under the 1 m answer).
- Prismoidal on 0–20 m: 5/3 × [0 + 7.46 + 4 × (10.85 + 9.58) + 2 × 9.74] = 181.1 m³, plus the end strip 13.2 m³
  = **194.3 m³** (5 % over).

Lesson: the prismoidal rule is not automatically better. This heap has two humps, and at 5 m spacing the sections miss
the dip between them. Keep the interval small compared with how quickly the shape changes: at 1, 2 and 3 m both rules
give 184 m³. Run `--interval 5` and check your hand answer against the script.

---

## Step 9. Compare, then write the report

| Method | Base | Pile A (m³) | Pile B (m³) |
|---|---|---|---|
| WebODM | Triangulate | | |
| WebODM | Plane | | |
| WebODM | Average / Lowest / Highest | | |
| Python | Plane in 1 m ring | | |
| Cross-sections | AEA / prismoidal | | |
| Toe test range | | | |

Then answer in your own words (reference answers: `reference_outputs/volume_results.md`):
1. How far apart are WebODM *Plane* and the Python check? Why do all summation methods agree within 1 % while the
   toe test moves the answer about 6 %?
2. Why are *Lowest* and *Highest* so far off?
3. Pile B is 184 m³ loose. How much is it in-situ? How many tonnes and tipper loads? Which number would you put in a
   measurement book, and what would you write in the remarks?
4. Why is Pile A's answer far less certain, in percent, than Pile B's?
5. What would you change on a real job? (GCPs measured by DGPS/RTK, a tape check distance, more overlap, lower and
   steady flying height, overcast light so shadows don't hide the toe, a field density test.)

Finally fill in `REPORT_TEMPLATE.md` for Pile B. Compare with `reference_outputs/survey_report_pileB.md`.

---

## Step 10. Indian practice — how this maps to a job in Tamil Nadu

- **Coordinates:** Namakkal (about 78.2° E) is in **UTM zone 44N** (EPSG:32644); the zone boundary is 78° E, so
  Coimbatore and the west of Tamil Nadu are in 43N (EPSG:32643). WebODM picks the zone automatically from the GPS.
- **Units:** quantities in cubic metres (cum), measurement-book entries usually to two decimals.
- **Initial and final levels, taken jointly.** On Indian sites the engineer and contractor record levels together
  before work starts and sign them. A drone survey can serve as that record only if both parties accept it and the
  control is agreed. Flown before digging and again after, it gives the cut volume directly (DSM before − DSM after),
  with no swell factor needed.
- **Level sheet.** Run `cross_sections.py ... --level-sheet my_levels.csv`: it writes chainage, offset, base RL and
  top RL every 1 m, like a level book. RLs are given from an assumed TBM of 100.000 m because this survey has no
  benchmark; on a real job use the project TBM.
- **Soil class, lead and lift.** Excavation and disposal rates depend on the soil class (soil, hard soil, soft rock,
  hard rock) and on the lead (carting distance) and lift (height) written into the schedule item. Note them in the
  report; the quantity alone does not price the work.
- **What gets paid:** many contracts pay excavation on in-situ quantities from levels before and after digging. When
  a stack is measured instead, the contract and the specification it cites (for example CPWD specifications or IS 1200
  Part 1) decide whether a deduction for voids applies. Look up the clause; never assume one.
- **Control:** for payment-grade work, use GCPs surveyed with DGPS/RTK or a total station, tied to the project
  benchmark, plus at least one check point that is not used in processing.
- **Drone rules:** flying a drone in India needs compliance with the Drone Rules, 2021 (registration on the Digital
  Sky platform, zone check, and a remote pilot certificate for most non-nano drones). Check current rules before any
  real flight.

---

## Step 11. Interview practice — say these out loud

Resume bullets for different jobs, a portfolio post and a 60-second answer are in `RESUME_LINES.md`. Use them only
once you can rebuild every number yourself.

- *"How does drone stockpile measurement work?"* Overlapping photos → matched points → 3D point cloud → DSM. Digitise
  the toe, define a base, sum height × cell area. Check with sections.
- *"What is the biggest source of error?"* The toe and the base, not the drone. On my heap, moving the toe 0.5 m
  changed the volume by about 6 %; the three summation methods agreed within 1 %.
- *"Why do you need GCPs?"* For true position, levels **and scale**. In my project the camera GPS heights were wrong;
  without correcting them the model tilted 40° and stretched 27 %, and the heap came out at 430 m³ instead of 184 m³.
  I caught it with a GPS check before processing and confirmed the scale with the concrete pipes.
- *"Loose or in-situ?"* A heap is loose. 184 m³ loose at 25 % swell is about 148 m³ in-situ, about 280 t, 19 tipper
  loads of 10 m³ (about 15 t each).
- *"How do you report accuracy?"* As a range with its causes: 184 m³ loose, range 168 to 198 m³ (toe ±0.5 m and base
  error); no GCPs; scale checked to about 1 %; swell and density assumed.
- *"DSM or DTM?"* DSM. On my heap the DTM's filter shaved about 0.75 m off the top and lost 12 % of the volume.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| WebODM stops with "out of memory" | Close other programs; set `pc-quality` **low** and `feature-quality` **medium**; with Docker Desktop, give it more RAM. |
| geo.txt seems ignored (site still tilted) | The file must be named exactly `geo.txt` and selected together with the photos. |
| "Points are out of bounds" in WebODM | Part of your outline is outside the map. Redraw inside it. |
| `No module named rasterio` | Run the `pip install -r requirements.txt` step again in the same terminal. |
| Volume much smaller than the reference | Your toe is inside the pile, so the base sits on the pile slope. Redraw on flat ground. |
| Toe test range is very wide | The ground around the pile is rough or the pile has no clear toe. Report the wide range honestly. |
