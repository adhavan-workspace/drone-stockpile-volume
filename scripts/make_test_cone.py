"""
make_test_cone.py - build a fake DSM with a cone-shaped pile of KNOWN volume,
so you can prove volume_check.py gives the right answer before trusting it on real data.

Cone: radius 10 m, height 4 m  ->  V = (1/3) x pi x r^2 x h = 418.9 m3
Ground: tilted 2 % towards the east, with +/- 2 cm of random noise (like a real DSM).

Usage:  python make_test_cone.py  (writes test_cone_dsm.tif and test_cone_outline.geojson here)
Then:   python volume_check.py --dsm test_cone_dsm.tif --polygon test_cone_outline.geojson
"""
import json
import numpy as np
import rasterio
from rasterio.transform import from_origin
from pyproj import Transformer

res = 0.05                    # 5 cm pixels, like our ODM DSM
x0, y0 = 600000.0, 3340000.0  # a UTM zone 14N corner (EPSG:32614), near the real site
n = 800                       # 40 m x 40 m tile
cx, cy, r, h = x0 + 20, y0 - 20, 10.0, 4.0

cols, rows = np.meshgrid(np.arange(n), np.arange(n))
X = x0 + (cols + 0.5) * res
Y = y0 - (rows + 0.5) * res
ground = 250.0 + 0.02 * (X - x0)
d = np.hypot(X - cx, Y - cy)
cone = np.clip(h * (1 - d / r), 0, None)
rng = np.random.default_rng(1)
dsm = (ground + cone + rng.normal(0, 0.02, X.shape)).astype("float32")

with rasterio.open("test_cone_dsm.tif", "w", driver="GTiff", height=n, width=n, count=1,
                   dtype="float32", crs="EPSG:32614", transform=from_origin(x0, y0, res, res)) as ds:
    ds.write(dsm, 1)

# Outline: a circle of radius 11 m (a little outside the toe, as you would draw it), in lon/lat
tr = Transformer.from_crs("EPSG:32614", "EPSG:4326", always_xy=True)
ang = np.linspace(0, 2 * np.pi, 40)
ring = [list(tr.transform(cx + 11 * np.cos(t), cy + 11 * np.sin(t))) for t in ang]
ring[-1] = ring[0]
gj = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": "test cone"},
      "geometry": {"type": "Polygon", "coordinates": [ring]}}]}
with open("test_cone_outline.geojson", "w") as f:
    json.dump(gj, f)
print("True cone volume = %.1f m3" % (np.pi * r * r * h / 3))
