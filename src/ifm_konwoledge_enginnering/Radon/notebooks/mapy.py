"""Draw county maps with numpy and matplotlib only (no geopandas).

Zastępcza wersja pliku mapy.py napisana według opisu z instrukcji projektu 4
(funkcje load_boundaries i draw_map). Jeśli masz oryginalny plik od prowadzącego, użyj go.

load_boundaries(path)  ->  {county code: GeoJSON geometry}
draw_map(ax, granice, values, ...)  draws one patch per polygon (outer ring only);
counties without a value (or with NaN) are grey.
"""
import json
import math
import sys
from pathlib import Path

import matplotlib
import numpy as np
from matplotlib import cm
from matplotlib.colors import Normalize
from matplotlib.patches import Patch, Polygon
from matplotlib.collections import PatchCollection

GREY = "#d0cfcb"


def load_boundaries(path) -> dict:
    """Read granice.geojson into {county code (str): geometry}."""
    doc = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    return {str(f["id"]): f["geometry"] for f in doc["features"]}


def _polygons(geometry) -> list[np.ndarray]:
    """Outer rings of a Polygon or MultiPolygon as (n, 2) arrays of (lon, lat)."""
    if geometry["type"] == "Polygon":
        rings = [geometry["coordinates"][0]]
    else:
        rings = [polygon[0] for polygon in geometry["coordinates"]]
    return [np.asarray(ring, dtype=float)[:, :2] for ring in rings]


def _centroid(rings: list[np.ndarray]) -> tuple[float, float]:
    """Area-weighted centroid of the largest ring (good enough for a marker)."""
    def area_centroid(xy):
        x, y = xy[:, 0], xy[:, 1]
        cross = x[:-1] * y[1:] - x[1:] * y[:-1]
        area = cross.sum() / 2
        if abs(area) < 1e-12:
            return 0.0, xy[:, 0].mean(), xy[:, 1].mean()
        cx = ((x[:-1] + x[1:]) * cross).sum() / (6 * area)
        cy = ((y[:-1] + y[1:]) * cross).sum() / (6 * area)
        return abs(area), cx, cy

    _, cx, cy = max(area_centroid(r) for r in rings)
    return cx, cy


def draw_map(ax, granice, values, cmap="viridis", vmin=None, vmax=None, label=None, center=None,
             categories=None, colors=None, mark=None, title=None):
    """Draw a choropleth map of counties on `ax`.

    values: dict or pandas Series {county code: value}; missing or NaN -> grey.
    cmap, vmin, vmax, label: colormap, scale limits and colorbar label.
    center: e.g. 0 makes the scale symmetric around that value (use with cmap="RdBu_r").
    categories: list of names; values are then category numbers 0, 1, ... and a legend
        replaces the colorbar. colors: one colour per category.
    mark: county codes marked with a cross (e.g. counties without training data).
    """
    values = {str(k): v for k, v in dict(values.items()).items()}
    patches, face, bounds = [], [], []
    numeric = [float(v) for v in values.values() if v is not None and not math.isnan(float(v))]
    if categories is None:
        low = min(numeric) if numeric else 0.0
        high = max(numeric) if numeric else 1.0
        if center is not None:
            half = max(abs(low - center), abs(high - center)) or 1.0
            low, high = center - half, center + half
        norm = Normalize(vmin=low if vmin is None else vmin, vmax=high if vmax is None else vmax)
        colormap = matplotlib.colormaps[cmap] if isinstance(cmap, str) else cmap
    else:
        palette = colors or [matplotlib.colormaps["tab10"](i % 10) for i in range(len(categories))]
    for code, geometry in granice.items():
        value = values.get(str(code))
        has_value = value is not None and not math.isnan(float(value))
        if not has_value:
            color = GREY
        elif categories is None:
            color = colormap(norm(float(value)))
        else:
            color = palette[int(value)]
        for ring in _polygons(geometry):
            patches.append(Polygon(ring, closed=True))
            face.append(color)
            bounds.append(ring)
    ax.add_collection(PatchCollection(patches, facecolors=face, edgecolors="white", linewidths=0.5))
    allxy = np.vstack(bounds)
    ax.set_xlim(allxy[:, 0].min(), allxy[:, 0].max())
    ax.set_ylim(allxy[:, 1].min(), allxy[:, 1].max())
    ax.set_aspect(1.0 / math.cos(math.radians(allxy[:, 1].mean())))  # degrees of longitude are shorter
    ax.axis("off")
    for code in mark or []:
        if str(code) in granice:
            cx, cy = _centroid(_polygons(granice[str(code)]))
            ax.plot(cx, cy, marker="x", color="black", markersize=5, linestyle="none")
    if categories is None:
        scalar = cm.ScalarMappable(norm=norm, cmap=colormap)
        ax.figure.colorbar(scalar, ax=ax, shrink=0.7, label=label)
    else:
        handles = [Patch(facecolor=palette[i], label=name) for i, name in enumerate(categories)]
        if any(str(c) not in values for c in granice):
            handles.append(Patch(facecolor=GREY, label="brak wartości"))
        ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=len(handles),
                  fontsize=8, frameon=False)
    if title:
        ax.set_title(title)
    return ax


if __name__ == "__main__":  # python mapy.py katalog_zestawu : example maps of one dataset
    import csv

    import matplotlib.pyplot as plt

    folder = Path(sys.argv[1])
    granice = load_boundaries(folder / "granice.geojson")
    with open(folder / "hrabstwa.csv", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    with open(folder / "dane.csv", encoding="utf-8-sig") as f:
        n = {}
        for r in csv.DictReader(f):
            n[r["county"]] = n.get(r["county"], 0) + 1
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    draw_map(axes[0], granice, {r["county"]: float(r["uranium"]) for r in rows}, label="uran [ppm]", title="Uran")
    draw_map(axes[1], granice, {r["county"]: float(n.get(r["county"], 0)) for r in rows}, cmap="Blues",
             label="liczba domów", title="Liczba domów uczących")
    fig.savefig("mapy_przyklad.png", bbox_inches="tight")
    print("zapisano mapy_przyklad.png")
