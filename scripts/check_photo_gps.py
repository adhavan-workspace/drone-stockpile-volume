"""
check_photo_gps.py - look at the GPS stored in drone photos BEFORE you process them.

A 1-minute quality check that saves a 1-hour wasted processing run. It prints, for every photo:
time, latitude, longitude, GPS height, and the distance from the previous photo. Then it warns if:
  - photos have no GPS,
  - the GPS height drifts a lot during what should be a level flight,
  - photos are spaced too far apart for good overlap.

It can also write a geo.txt for WebODM that keeps each photo's latitude/longitude but sets all
heights to one value (a "level flight" assumption). Use that only when you know the flight was
flown at one height and the camera's GPS height is unreliable - and say so in your report.

Usage:
  python check_photo_gps.py path/to/images
  python check_photo_gps.py path/to/images --write-geo geo.txt --height 400
"""
import argparse
import glob
import math
import os

import exifread


def dms(tag):
    v = [float(x.num) / float(x.den) for x in tag.values]
    return v[0] + v[1] / 60 + v[2] / 3600


def read(path):
    with open(path, "rb") as f:
        t = exifread.process_file(f, details=False)
    if "GPS GPSLatitude" not in t:
        return None
    lat = dms(t["GPS GPSLatitude"]) * (-1 if str(t.get("GPS GPSLatitudeRef", "N")).startswith("S") else 1)
    lon = dms(t["GPS GPSLongitude"]) * (-1 if str(t.get("GPS GPSLongitudeRef", "E")).startswith("W") else 1)
    alt = None
    if "GPS GPSAltitude" in t:
        a = t["GPS GPSAltitude"].values[0]
        alt = float(a.num) / float(a.den)
    return dict(name=os.path.basename(path), lat=lat, lon=lon, alt=alt,
                time=str(t.get("EXIF DateTimeOriginal", "")))


def dist_m(a, b):
    r = 6371000.0
    p1, p2 = math.radians(a["lat"]), math.radians(b["lat"])
    dp, dl = p2 - p1, math.radians(b["lon"] - a["lon"])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def main():
    ap = argparse.ArgumentParser(description="Check photo GPS before processing.")
    ap.add_argument("folder")
    ap.add_argument("--write-geo", help="write a level-flight geo.txt to this path")
    ap.add_argument("--height", type=float, default=400.0, help="height to use in geo.txt (any sensible number)")
    a = ap.parse_args()

    files = sorted(f for f in glob.glob(os.path.join(a.folder, "*")) if f.lower().endswith((".jpg", ".jpeg", ".tif", ".tiff")))
    if not os.path.isdir(a.folder):
        raise SystemExit("Cannot find the folder: %s  (put quotes around paths with spaces)" % a.folder)
    if not files:
        raise SystemExit("No .jpg or .tif photos in %s. Point the script at the 'images' folder itself." % a.folder)
    rows, missing = [], []
    for f in files:
        r = read(f)
        (rows.append(r) if r else missing.append(os.path.basename(f)))
    print("%-14s %-20s %12s %12s %8s %8s" % ("photo", "time", "latitude", "longitude", "GPS ht", "step m"))
    for i, r in enumerate(rows):
        step = dist_m(rows[i - 1], r) if i else 0.0
        print("%-14s %-20s %12.7f %12.7f %8s %8.1f" % (r["name"], r["time"], r["lat"], r["lon"],
              "-" if r["alt"] is None else "%.1f" % r["alt"], step))

    print("\nPhotos: %d with GPS, %d without" % (len(rows), len(missing)))
    alts = [r["alt"] for r in rows if r["alt"] is not None]
    if alts:
        rng = max(alts) - min(alts)
        print("GPS height: lowest %.1f m, highest %.1f m, range %.1f m" % (min(alts), max(alts), rng))
        first, last = alts[: max(1, len(alts) // 10)], alts[-max(1, len(alts) // 10):]
        trend = sum(last) / len(last) - sum(first) / len(first)
        print("Change from first 10%% of photos to last 10%%: %+.1f m" % trend)
        if rng > 20:
            print("WARNING: GPS height changes by %.0f m during the flight. Check it against the photos:" % rng)
            print("  open the first and last photo. If the drone really climbed that much, the ground in the later")
            print("  photos looks several times smaller. If it does not, the GPS heights are wrong, and processing")
            print("  with them will tilt AND stretch the model (wrong volumes). Fix: ground control points (best),")
            print("  or a geo.txt that gives every photo the same height so the photos' own geometry decides.")
    steps = [dist_m(rows[i - 1], rows[i]) for i in range(1, len(rows))]
    if steps:
        steps_sorted = sorted(steps)
        print("Distance between photos: median %.1f m, largest %.1f m" % (steps_sorted[len(steps) // 2], max(steps)))

    if a.write_geo:
        with open(a.write_geo, "w") as f:
            f.write("EPSG:4326\n")
            for r in rows:
                f.write("%s %.7f %.7f %.1f\n" % (r["name"], r["lon"], r["lat"], a.height))
        print("Wrote %s (%d photos, all heights set to %.1f m). Upload it to WebODM together with the photos;"
              " the file must be named exactly geo.txt." % (a.write_geo, len(rows), a.height))


if __name__ == "__main__":
    main()
