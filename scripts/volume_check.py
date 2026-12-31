"""
volume_check.py - stockpile volume from a drone DSM, written for site use.

It is an independent check on WebODM's "Measure volume" number, and it also turns the
measured (loose) volume into the quantities a site engineer actually needs: in-situ (bank)
volume, compacted volume, tonnes and truck loads.

How it works (plain words):
  1. Read the DSM (GeoTIFF: every pixel = height of the top surface, in metres).
  2. Read the pile outline (polygon drawn at the toe, saved as GeoJSON).
  3. Base = the ground under the pile. We fit a flat, tilted plane through every DSM pixel
     in a ring just OUTSIDE the outline (width --ring). The ring is on undisturbed ground.
  4. Height above base for each pixel inside the outline; volume = sum(height x pixel area).
     Positive = fill (the pile). Negative = cut (below the base).
  5. Uncertainty, two ways:
       - base error: the plane's own standard error, times the area;
       - toe test: the outline is moved 0.5 m in and 0.5 m out and the volume recomputed.
         Where you draw the toe is usually the biggest single source of error.
  6. Conversions (only if you give the factors):
       loose (as measured in a heap) -> bank (in-situ) = loose / (1 + swell)
       bank -> compacted fill      = bank x (1 - shrink)
       tonnes = bank volume x bank density;  loads = loose volume / truck body volume

Usage:
  python volume_check.py --dsm dsm.tif --polygon outline.geojson
  python volume_check.py --dsm dsm.tif --polygon outline.geojson --swell 0.25 --shrink 0.10 \
         --density 1.9 --truck 10 --plot check.png

Typical textbook factors (confirm on site with a field density test / your contract):
  common earth: swell 0.25, bank density about 1.9 t/m3;  clay: swell 0.30-0.40;
  sand/gravel: swell 0.10-0.15;  blasted rock: swell 0.50-0.65.
"""
import argparse
import json

import numpy as np
import rasterio
import shapely
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry import shape, mapping
from pyproj import CRS, Transformer


def need_file(path, what):
    """Stop with a plain message (not a long error) if an input file is missing or unreadable."""
    import os
    if not os.path.isfile(path):
        raise SystemExit("Cannot find the %s file: %s\n  Check the name and folder. Put quotes around paths with spaces." % (what, path))


def check_dsm(path):
    need_file(path, "DSM")
    try:
        with rasterio.open(path) as ds:
            return ds.crs
    except rasterio.errors.RasterioIOError:
        raise SystemExit("%s is not a GeoTIFF the script can read. Use dsm.tif from WebODM's All Assets (odm_dem folder)." % path)


def load_polygon(path, dsm_crs):
    """Read the first polygon in a GeoJSON file and return it in the DSM's coordinates."""
    need_file(path, "outline (GeoJSON)")
    try:
        with open(path, encoding="utf-8") as f:
            gj = json.load(f)
    except ValueError:
        raise SystemExit("%s is not a GeoJSON file. Use WebODM's 'Export to GeoJSON' on your measurement." % path)
    feats = gj["features"] if gj.get("type") == "FeatureCollection" else [gj]
    geom = None
    for ft in feats:
        g = ft.get("geometry", ft)
        if g and g.get("type") in ("Polygon", "MultiPolygon"):
            geom = shape(g)
            break
    if geom is None:
        raise SystemExit("No polygon found in " + path)
    src = CRS.from_epsg(4326)  # GeoJSON default (WebODM exports this)
    if "crs" in gj:            # QGIS adds a 'crs' member when it is something else
        src = CRS.from_user_input(gj["crs"]["properties"]["name"])
    if src != CRS.from_user_input(dsm_crs):
        tr = Transformer.from_crs(src, dsm_crs, always_xy=True)
        geom = shapely.transform(geom, lambda c: np.column_stack(tr.transform(c[:, 0], c[:, 1])))
    return geom


def outline_info(path):
    """How many polygons the file holds, and WebODM's own volume if it exported one."""
    with open(path, encoding="utf-8") as f:
        gj = json.load(f)
    feats = gj["features"] if gj.get("type") == "FeatureCollection" else [gj]
    polys = [ft for ft in feats if (ft.get("geometry") or {}).get("type") in ("Polygon", "MultiPolygon")]
    props = (polys[0].get("properties") or {}) if polys else {}
    return len(polys), props


def read_patch(dsm_path, poly, margin):
    """Read the DSM around the polygon. Returns heights, X, Y grids, transform, pixel area."""
    with rasterio.open(dsm_path) as ds:
        if ds.crs is None or not CRS.from_user_input(ds.crs).is_projected:
            raise SystemExit("The DSM must be in a projected system in metres (ODM outputs UTM).")
        minx, miny, maxx, maxy = poly.buffer(margin + 3 * abs(ds.res[0])).bounds
        win = from_bounds(minx, miny, maxx, maxy, ds.transform).round_offsets().round_lengths()
        z = ds.read(1, window=win, masked=True, boundless=True).astype("float64").filled(np.nan)
        tf = ds.window_transform(win)
        px_area = abs(ds.res[0] * ds.res[1])
    rows, cols = np.indices(z.shape)
    xs, ys = rasterio.transform.xy(tf, rows.ravel(), cols.ravel())
    return z, np.asarray(xs).reshape(z.shape), np.asarray(ys).reshape(z.shape), tf, px_area


def fit_base(z, X, Y, tf, poly, ring_w):
    """Least-squares plane through DSM pixels in a ring outside the outline."""
    ring = poly.buffer(ring_w).difference(poly)
    inring = ~geometry_mask([mapping(ring)], z.shape, tf, all_touched=False)
    ok = inring & np.isfinite(z)
    if ok.sum() < 10:
        raise SystemExit("Too few DSM pixels in the base ring: widen --ring or check the outline.")
    x0, y0 = X[ok].mean(), Y[ok].mean()
    A = np.column_stack([X[ok] - x0, Y[ok] - y0, np.ones(ok.sum())])
    p, *_ = np.linalg.lstsq(A, z[ok], rcond=None)
    resid = z[ok] - A @ p
    sd = float(np.std(resid, ddof=3))
    # Ring pixels are not independent (a DSM is smooth over about 1 m), so count roughly one
    # independent point per square metre of ring when estimating the plane's standard error.
    n_eff = max(4.0, ring.area)
    se_level = sd / np.sqrt(n_eff)
    base = p[0] * (X - x0) + p[1] * (Y - y0) + p[2]
    return dict(base=base, slope_pct=100 * float(np.hypot(p[0], p[1])), sd=sd,
                se_level=float(se_level), ring=ring, ok_pixels=int(ok.sum()))


def volumes(z, base, tf, poly, px_area):
    inside = ~geometry_mask([mapping(poly)], z.shape, tf, all_touched=False)
    use = inside & np.isfinite(z)
    h = np.where(use, z - base, np.nan)
    return dict(
        fill=float(np.nansum(np.where(h > 0, h, 0)) * px_area),
        cut=float(-np.nansum(np.where(h < 0, h, 0)) * px_area),
        area=float(use.sum() * px_area),
        empty=int((inside & ~np.isfinite(z)).sum()),
        hmax=float(np.nanmax(h)) if use.any() else float("nan"),
        h=h,
    )


def measure(dsm_path, poly, ring_w):
    """Full measurement for one outline. Used by this script and by cross_sections.py."""
    z, X, Y, tf, px = read_patch(dsm_path, poly, ring_w + 1.0)
    b = fit_base(z, X, Y, tf, poly, ring_w)
    v = volumes(z, b["base"], tf, poly, px)
    v["net"] = v["fill"] - v["cut"]
    return z, X, Y, tf, px, b, v


def main():
    ap = argparse.ArgumentParser(description="Stockpile volume from a DSM, with base plane, toe test and conversions.")
    ap.add_argument("--dsm", required=True, help="DSM GeoTIFF (e.g. odm_dem/dsm.tif)")
    ap.add_argument("--polygon", required=True, help="GeoJSON outline of the pile, drawn at the toe")
    ap.add_argument("--ring", type=float, default=1.0, help="width (m) of the base ring outside the outline (default 1.0)")
    ap.add_argument("--swell", type=float, help="swell (bulking) factor, e.g. 0.25 for common earth")
    ap.add_argument("--shrink", type=float, help="shrinkage from bank to compacted, e.g. 0.10")
    ap.add_argument("--density", type=float, help="bank (in-situ) density in t/m3, e.g. 1.9")
    ap.add_argument("--truck", type=float, help="truck body volume in loose m3 per load, e.g. 10")
    ap.add_argument("--no-toe-test", action="store_true", help="skip the +/-0.5 m outline test (faster)")
    ap.add_argument("--plot", help="optional PNG picture of the result")
    a = ap.parse_args()

    dsm_crs = check_dsm(a.dsm)
    poly = load_polygon(a.polygon, dsm_crs)
    z, X, Y, tf, px, b, v = measure(a.dsm, poly, a.ring)
    base_err = b["se_level"] * v["area"]

    n_poly, props = outline_info(a.polygon)
    print("=== Stockpile volume check ===")
    if n_poly > 1:
        print("NOTE: the outline file holds %d polygons; using the first one only." % n_poly)
    print("DSM pixel size            : %.3f m" % abs(tf.a))
    print("Outline area              : %.1f m2  (%d empty DSM pixels inside)" % (v["area"], v["empty"]))
    print("Base plane                : slope %.2f %%, fitted to %d pixels in a %.1f m ring" % (b["slope_pct"], b["ok_pixels"], a.ring))
    print("Ground roughness in ring  : +/- %.2f m (standard deviation about the plane)" % b["sd"])
    print("Max height above base     : %.2f m" % v["hmax"])
    # Sanity check: loose soil and sand rest at roughly 30 to 37 degrees (angle of repose).
    from scipy import ndimage
    zs = ndimage.uniform_filter(np.nan_to_num(z, nan=float(np.nanmedian(z))), max(1, int(round(0.5 / abs(tf.a)))))
    gy, gx = np.gradient(zs, abs(tf.a))
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    on_pile = np.isfinite(v["h"]) & (v["h"] > 0.2)
    if on_pile.sum() > 50:
        s50, s90 = np.percentile(slope[on_pile], [50, 90])
        print("Pile side slopes          : median %.0f deg, steepest 10%% above %.0f deg (loose soil rests at about 30-37 deg)" % (s50, s90))
        if s90 > 45:
            print("  CHECK: slopes much steeper than a loose heap can stand - noise, vegetation or objects in the outline?")
    print("FILL volume (pile)        : %.1f m3" % v["fill"])
    print("CUT volume (below base)   : %.1f m3" % v["cut"])
    print("NET volume = LOOSE volume : %.1f m3" % v["net"])
    print("Base-level uncertainty    : +/- %.1f m3 (plane standard error %.3f m x area)" % (base_err, b["se_level"]))
    if "Volume" in props and props.get("UnitSystem", "metric") == "metric":
        wv = float(props["Volume"])
        print("WebODM volume in this file: %.1f m3 (base: %s) -> this check differs by %+.1f %%"
              % (wv, props.get("BaseSurface", "?"), 100 * (v["net"] - wv) / wv if wv else float("nan")))

    lo, hi = v["net"] - base_err, v["net"] + base_err
    if not a.no_toe_test:
        nets = {}
        for d in (-0.5, 0.5):
            p2 = poly.buffer(d, join_style=2)
            try:
                nets[d] = measure(a.dsm, p2, a.ring)[6]["net"]
            except SystemExit:
                nets[d] = float("nan")
        print("Toe test, outline 0.5 m in : %.1f m3" % nets[-0.5])
        print("Toe test, outline 0.5 m out: %.1f m3" % nets[0.5])
        vals = [x for x in (nets[-0.5], nets[0.5]) if np.isfinite(x)]
        lo = min([lo] + [x - base_err for x in vals])
        hi = max([hi] + [x + base_err for x in vals])
    print("Defendable range (loose)  : %.0f to %.0f m3" % (lo, hi))

    if a.swell is not None:
        bank = v["net"] / (1 + a.swell)
        print("--- Conversions (factors you supplied) ---")
        print("BANK (in-situ) volume     : %.1f m3  = loose / (1 + %.2f)" % (bank, a.swell))
        if a.shrink is not None:
            print("COMPACTED fill volume     : %.1f m3  = bank x (1 - %.2f)" % (bank * (1 - a.shrink), a.shrink))
        if a.density is not None:
            print("Weight                    : %.0f t  = bank x %.2f t/m3" % (bank * a.density, a.density))
    if a.truck:
        print("Truck loads               : %.1f loads of %.0f m3 loose (round up: %d)" % (v["net"] / a.truck, a.truck, int(np.ceil(v["net"] / a.truck))))

    if a.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        ext = (tf.c, tf.c + tf.a * z.shape[1], tf.f + tf.e * z.shape[0], tf.f)
        fig, ax = plt.subplots(1, 2, figsize=(11, 4.8))
        im0 = ax[0].imshow(z, extent=ext, cmap="terrain")
        ax[0].plot(*poly.exterior.xy, "r-", lw=1.5, label="pile outline (toe)")
        ax[0].plot(*poly.buffer(a.ring).exterior.xy, "k--", lw=1, label="base ring")
        ax[0].set_title("DSM height (m)")
        ax[0].legend(loc="lower right", fontsize=8)
        fig.colorbar(im0, ax=ax[0], shrink=0.8)
        im1 = ax[1].imshow(v["h"], extent=ext, cmap="RdYlBu_r")
        ax[1].plot(*poly.exterior.xy, "k-", lw=1)
        ax[1].set_title("Height above base (m)\nloose volume %.0f m3 (range %.0f to %.0f)" % (v["net"], lo, hi))
        fig.colorbar(im1, ax=ax[1], shrink=0.8)
        for x in ax:
            x.set_xlabel("Easting (m)")
            x.ticklabel_format(useOffset=False, style="plain")
            x.tick_params(labelsize=7)
            x.xaxis.set_major_locator(plt.MaxNLocator(4))
        ax[0].set_ylabel("Northing (m)")
        fig.tight_layout()
        fig.savefig(a.plot, dpi=130)
        print("Saved picture:", a.plot)


if __name__ == "__main__":
    main()
