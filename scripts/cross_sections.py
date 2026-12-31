"""
cross_sections.py - the surveyor's way: volume of a pile from cross-sections and from a level grid.

This is how earthwork has been measured for a hundred years, and how it is written into a
measurement book: take sections across the heap at a fixed interval (chainage), work out the
area of each section above the base, then

  Average-end-area (trapezoidal) rule:  V = d x [ (A1 + An)/2 + A2 + A3 + ... + A(n-1) ]
  Prismoidal (Simpson's) rule:          V = d/3 x [ A1 + An + 4(A2 + A4 + ...) + 2(A3 + A5 + ...) ]
                                        (needs an odd number of sections)

It also does a "spot level grid" check: read the DSM only at grid points every --grid metres
(like levelling with an auto level and staff on a 1 m or 2 m grid), and V = sum(height x grid cell area).

The base is the same as volume_check.py: a plane fitted through a ring of ground outside the outline,
so differences between methods come from the method, not from the base.

Usage:
  python cross_sections.py --dsm dsm.tif --polygon outline.geojson
  python cross_sections.py --dsm dsm.tif --polygon outline.geojson --interval 1 --grid 1 \
         --csv sections.csv --plot sections.png
"""
import argparse
import csv

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from shapely.geometry import mapping

from volume_check import check_dsm, load_polygon, measure


def bilinear(z, tf, xs, ys):
    """Sample a grid at map coordinates (nearest pixel is fine at 5 cm)."""
    rows, cols = rasterio.transform.rowcol(tf, xs, ys)
    rows, cols = np.asarray(rows), np.asarray(cols)
    ok = (rows >= 0) & (rows < z.shape[0]) & (cols >= 0) & (cols < z.shape[1])
    out = np.full(len(xs), np.nan)
    out[ok] = z[rows[ok], cols[ok]]
    return out


def main():
    ap = argparse.ArgumentParser(description="Pile volume by cross-sections and by a spot-level grid.")
    ap.add_argument("--dsm", required=True)
    ap.add_argument("--polygon", required=True)
    ap.add_argument("--ring", type=float, default=1.0, help="base ring width in m (same meaning as volume_check.py)")
    ap.add_argument("--interval", type=float, default=1.0, help="distance between cross-sections in m (default 1)")
    ap.add_argument("--grid", type=float, default=1.0, help="spot-level grid spacing in m (default 1)")
    ap.add_argument("--csv", help="write the section table (chainage, area) to this CSV")
    ap.add_argument("--level-sheet", help="write a level-book style sheet (chainage, offset, RLs) to this CSV")
    ap.add_argument("--offset-step", type=float, default=1.0, help="offset spacing (m) in the level sheet (default 1)")
    ap.add_argument("--tbm", type=float, default=100.0, help="assumed RL of the base plane at the pile centre (default 100.000)")
    ap.add_argument("--plot", help="save a picture of the sections")
    a = ap.parse_args()

    crs = check_dsm(a.dsm)
    poly = load_polygon(a.polygon, crs)
    z, X, Y, tf, px, b, v = measure(a.dsm, poly, a.ring)
    h = z - b["base"]                      # height above base everywhere in the patch
    inside = ~geometry_mask([mapping(poly)], z.shape, tf, all_touched=False)

    # Baseline along the pile's long axis (long side of the smallest rotated rectangle)
    rect = np.array(poly.minimum_rotated_rectangle.exterior.coords)[:4]
    sides = [rect[(i + 1) % 4] - rect[i] for i in range(4)]
    k = int(np.argmax([np.hypot(*s) for s in sides[:2]]))
    axis = sides[k] / np.hypot(*sides[k])
    normal = np.array([-axis[1], axis[0]])
    c = np.array(poly.centroid.coords[0])
    proj = (np.array(poly.exterior.coords) - c) @ axis
    s0, s1 = proj.min(), proj.max()
    half_w = np.abs((np.array(poly.exterior.coords) - c) @ normal).max() + 1.0

    # Sections at chainage 0, d, 2d ... across the axis, plus a last section at the far end of the pile
    # (so the final, shorter strip is not lost when the length is not a whole number of intervals)
    L = s1 - s0
    chain = np.arange(0.0, L, a.interval)
    if L - chain[-1] > 1e-6:
        chain = np.append(chain, L)
    n = len(chain)
    step = 0.05
    areas, profiles = [], []
    for ch in chain:
        p = c + axis * (s0 + ch)
        t = np.arange(-half_w, half_w + step / 2, step)
        xs, ys = p[0] + normal[0] * t, p[1] + normal[1] * t
        hh = bilinear(h, tf, xs, ys)
        inn = bilinear(inside.astype(float), tf, xs, ys) > 0.5
        hh_in = np.where(inn & np.isfinite(hh), hh, 0.0)
        areas.append(float(np.sum(hh_in) * step))   # net section area (fill minus cut), m2
        profiles.append((t, np.where(inn, hh, np.nan), ch))
    areas = np.array(areas)

    d = a.interval
    gaps = np.diff(chain)                      # all equal to d except possibly the last one
    v_aea = float(np.sum(gaps * (areas[:-1] + areas[1:]) / 2)) if n > 1 else 0.0
    # Prismoidal (Simpson's) rule needs equal spacing and an odd number of sections:
    # use it on the equally spaced part, and average-end-area for any leftover strip(s).
    n_eq = n if abs(gaps[-1] - d) < 1e-6 else n - 1      # sections that are equally spaced
    m = n_eq if n_eq % 2 == 1 else n_eq - 1
    if m >= 3:
        A = areas[:m]
        v_simp = d / 3 * (A[0] + A[-1] + 4 * A[1:-1:2].sum() + 2 * A[2:-1:2].sum())
        v_simp += float(np.sum(gaps[m - 1:] * (areas[m - 1:-1] + areas[m:]) / 2))
    else:
        v_simp = float("nan")

    # Spot-level grid
    g = a.grid
    gx = np.arange(np.floor(poly.bounds[0] / g) * g + g / 2, poly.bounds[2], g)
    gy = np.arange(np.floor(poly.bounds[1] / g) * g + g / 2, poly.bounds[3], g)
    GX, GY = np.meshgrid(gx, gy)
    gh = bilinear(h, tf, GX.ravel(), GY.ravel())
    gin = bilinear(inside.astype(float), tf, GX.ravel(), GY.ravel()) > 0.5
    v_grid = float(np.nansum(np.where(gin, gh, 0.0)) * g * g)
    n_pts = int(gin.sum())

    print("=== Cross-section and level-grid check ===")
    print("Pile length along axis      : %.1f m, %d sections every %.1f m (last one at the pile end)" % (L, n, d))
    print("Largest section area        : %.2f m2 at chainage %.1f m" % (areas.max(), chain[np.argmax(areas)]))
    print("Average-end-area volume     : %.1f m3" % v_aea)
    print("Prismoidal (Simpson) volume : %.1f m3" % v_simp)
    print("Spot-level grid (%.1f m)     : %.1f m3 from %d levels" % (g, v_grid, n_pts))
    print("DSM full-grid (all pixels)  : %.1f m3 (same as volume_check.py NET)" % v["net"])

    if a.csv:
        with open(a.csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["chainage_m", "section_area_m2", "mean_area_m2", "interval_m", "strip_volume_m3"])
            for i, (ch, ar) in enumerate(zip(chain, areas)):
                if i == 0:
                    w.writerow([f"{ch:.2f}", f"{ar:.2f}", "", "", ""])
                else:
                    ma = (areas[i - 1] + ar) / 2
                    gi = chain[i] - chain[i - 1]
                    w.writerow([f"{ch:.2f}", f"{ar:.2f}", f"{ma:.2f}", f"{gi:.2f}", f"{ma * gi:.2f}"])
            w.writerow(["TOTAL (average end area)", "", "", "", f"{v_aea:.2f}"])
        print("Section table written to", a.csv)

    if a.level_sheet:
        # Level-book style: RLs relative to an assumed TBM, as is usual on site when no benchmark is tied in.
        # Base plane at the pile centre is given RL = --tbm (100.000); other RLs follow the DSM differences.
        cbase = bilinear(b["base"], tf, [c[0]], [c[1]])[0]
        with open(a.level_sheet, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["chainage_m", "offset_m (- left, + right)", "base_RL_m", "top_RL_m", "height_m"])
            for ch in chain:
                p = c + axis * (s0 + ch)
                offs = np.arange(-np.floor(half_w), np.floor(half_w) + 1e-9, a.offset_step)
                xs, ys = p[0] + normal[0] * offs, p[1] + normal[1] * offs
                zz = bilinear(z, tf, xs, ys)
                bb = bilinear(b["base"], tf, xs, ys)
                inn = bilinear(inside.astype(float), tf, xs, ys) > 0.5
                for o, zt, zb, ok in zip(offs, zz, bb, inn):
                    if ok and np.isfinite(zt):
                        w.writerow([f"{ch:.2f}", f"{o:+.1f}", f"{a.tbm + zb - cbase:.3f}", f"{a.tbm + zt - cbase:.3f}", f"{zt - zb:.3f}"])
        print("Level sheet written to", a.level_sheet, "(RLs relative to assumed TBM %.3f at the base, pile centre)" % a.tbm)

    if a.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig = plt.figure(figsize=(12, 6.5))
        ax0 = fig.add_axes([0.04, 0.1, 0.32, 0.8])
        ext = (tf.c, tf.c + tf.a * z.shape[1], tf.f + tf.e * z.shape[0], tf.f)
        ax0.imshow(np.where(inside, h, np.nan), extent=ext, cmap="RdYlBu_r")
        ax0.plot(*poly.exterior.xy, "k-", lw=1)
        for ch in chain:
            p = c + axis * (s0 + ch)
            q0, q1 = p - normal * half_w, p + normal * half_w
            ax0.plot([q0[0], q1[0]], [q0[1], q1[1]], "-", color="0.3", lw=0.5)
        ax0.plot(GX.ravel()[gin], GY.ravel()[gin], "k.", ms=2)
        ax0.set_title("Plan: section lines and %.0f m level grid" % g, fontsize=9)
        ax0.ticklabel_format(useOffset=False, style="plain")
        ax0.tick_params(labelsize=6)
        ax0.xaxis.set_major_locator(plt.MaxNLocator(3))
        ax1 = fig.add_axes([0.42, 0.55, 0.55, 0.38])
        sel = np.linspace(0, n - 1, min(n, 8)).astype(int)
        for i in sel:
            t, hh, ch = profiles[i]
            ax1.plot(t, hh, lw=1, label="ch %.0f m" % ch)
        ax1.axhline(0, color="k", lw=0.8)
        ax1.set_xlabel("offset across the pile (m)")
        ax1.set_ylabel("height above base (m)")
        ax1.legend(fontsize=6, ncol=4)
        ax1.set_title("Cross-sections (height above base)", fontsize=9)
        ax2 = fig.add_axes([0.42, 0.1, 0.55, 0.32])
        ax2.bar(chain, areas, width=min(d, 1.0) * 0.8, color="tab:brown")
        ax2.set_xlabel("chainage along pile (m)")
        ax2.set_ylabel("section area (m2)")
        ax2.set_title("Area of each section: AEA %.0f m3, prismoidal %.0f m3, grid %.0f m3" % (v_aea, v_simp, v_grid), fontsize=9)
        fig.savefig(a.plot, dpi=120)
        print("Saved picture:", a.plot)


if __name__ == "__main__":
    main()
