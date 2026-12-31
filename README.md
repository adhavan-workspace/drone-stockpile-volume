# Drone survey stockpile volume

> Part of [Adhavan S K's portfolio](https://adhavan-workspace.github.io/) · [Project page](https://adhavan-workspace.github.io/drone-stockpile-volume/)

| | |
|---|---|
| **What it is** | Volume of an excavated-soil heap from 77 drone photos of a real construction site, cross-checked three ways and written up as a survey report |
| **Tools** | WebODM (free, runs OpenDroneMap), QGIS optional, Python 3 with the libraries in `scripts/requirements.txt` |
| **Start here** | `GUIDE.md` |
| **How to rerun** | Download the free *odm_data_caliterra* photo set (link and credit below), process it in WebODM with `inputs/geo.txt`, then `pip install -r scripts/requirements.txt` and run the scripts in `scripts/` as the guide says |
| **Checklist** | `CHECKLIST.md`: tick each step and compare with the expected result |
| **For the portfolio** | `RESUME_LINES.md` (resume wording) |
| **Reference answer** | `reference_outputs/volume_results.md` and the filled report `reference_outputs/survey_report_pileB.md` |
| **Review log** | `CRITIQUE_LOG.md` |

The photos themselves are not stored here (273 MB). The guide and the Data section below say where to get them.

---

# 05 — Drone survey stockpile volume (WebODM / OpenDroneMap)

A step-by-step practice project. Start with **GUIDE.md** and follow it step by step on your own laptop.

**The site job:** an excavated-soil heap beside a trench. How much is in it (loose and in-situ), how many tonnes and
tipper loads, and how sure are we? Built from 77 aerial photos of a real construction site, measured three ways
(WebODM, a Python DSM script, and cross-sections by average-end-area and prismoidal rule), written up as a survey
report with a measurement-sheet entry.

**Reference answer (Pile B):** **184 m³ loose (range 168 to 198 m³) ≈ 148 m³ in-situ ≈ 280 t ≈ 19 loads of 10 m³.**
WebODM Plane 178 m³, Python 184 m³, cross-sections 184 m³. Details: `reference_outputs/volume_results.md`.

**For a hiring manager:** see `reference_outputs/portfolio_summary.png` (one-page picture) and `RESUME_LINES.md`.

## Folder

| Path | Contents |
|---|---|
| `GUIDE.md` | Step-by-step instructions, laptop specs, Indian practice notes, interview questions, troubleshooting |
| `CHECKLIST.md` | One row per step with the result you should see |
| `REPORT_TEMPLATE.md` | Stockpile survey report template with a measurement-book entry (fill it for Pile B) |
| `CRITIQUE_LOG.md` | What each review round found and fixed |
| `RESUME_LINES.md` | Honest resume bullets by role, keywords, portfolio post, 60-second interview answer |
| `inputs/geo.txt` | Photo locations with GPS heights replaced (fixes the dataset's bad GPS heights) |
| `inputs/pileA_sand_outline.geojson`, `inputs/pileB_soil_outline.geojson` | Reference pile outlines (WGS84) |
| `scripts/check_photo_gps.py` | 1-minute check of photo GPS before processing; can write geo.txt |
| `scripts/volume_check.py` | Volume from a DSM: base plane, toe test, range, bank/compacted/tonnes/loads |
| `scripts/cross_sections.py` | Volume by cross-sections (AEA and prismoidal) and a spot-level grid; section table and level-book sheet (CSV) |
| `scripts/make_test_cone.py` | Test DSM with a cone of known volume (418.9 m³) |
| `scripts/requirements.txt` | Python libraries |
| `reference_outputs/` | Answers, filled report with annexures, portfolio picture, figures, 1 MB practice DSM, ODM quality report |

## Data

Photos are **not** copied here (273 MB). Download OpenDroneMap's sample dataset **odm_data_caliterra** from GitHub
(Code → Download ZIP): 77 photos, Canon PowerShot SX260 HS, 19 Oct 2014, Dripping Springs, Texas.
Licence CC0 1.0 (public domain); photos by Dennis Baldwin. Credit: "Caliterra dataset, OpenDroneMap / Dennis Baldwin (CC0)".

## Honest limits (say these in interviews)

- No ground control points: absolute positions and levels are only as good as camera GPS (metres).
- The camera's GPS heights were wrong (about +106 m logged from first to last photo; about +22 m real). Uncorrected, the model tilted 40° and
  stretched 27 %, and the heap measured 430 m³. `geo.txt` removes the bad heights; scale was then checked against
  standard concrete pipes (inferred size, not tape-measured).
- The answer depends most on where the toe is drawn (±6 % for ±0.5 m) — report the range.
- Swell, shrinkage and density are textbook values, not tested.
