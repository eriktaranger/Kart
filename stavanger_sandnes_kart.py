import importlib
import math
import subprocess
import sys
import webbrowser
from pathlib import Path


def ensure_package(pip_name, import_name=None):
    name = import_name or pip_name
    try:
        importlib.import_module(name)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])


ensure_package("folium")
ensure_package("shapely")

import folium
from shapely.geometry import Point
from shapely.ops import transform


STAVANGER = (58.9701, 5.7309)
SANDNES = (58.8517, 5.7386)
BRYNE = (58.7361, 5.6584)
EGERSUND = (58.4513, 5.9989)
RADIUS_M = 6600


def latlon_to_xy(lat, lon, lat0):
    R = 6371000.0
    x = math.radians(lon) * R * math.cos(math.radians(lat0))
    y = math.radians(lat) * R
    return x, y


def xy_to_latlon(x, y, lat0):
    R = 6371000.0
    lat = math.degrees(y / R)
    lon = math.degrees(x / (R * math.cos(math.radians(lat0))))
    return lat, lon


def build_overlap_polygon():
    lat0 = (STAVANGER[0] + SANDNES[0]) / 2.0

    sx, sy = latlon_to_xy(STAVANGER[0], STAVANGER[1], lat0)
    nx, ny = latlon_to_xy(SANDNES[0], SANDNES[1], lat0)

    c1 = Point(sx, sy).buffer(RADIUS_M, resolution=128)
    c2 = Point(nx, ny).buffer(RADIUS_M, resolution=128)
    overlap = c1.intersection(c2)

    def projector(x, y, z=None):
        lat, lon = xy_to_latlon(x, y, lat0)
        return lon, lat

    overlap_ll = transform(projector, overlap)
    return overlap_ll


def polygon_to_latlon_coords(poly):
    coords = []
    for lon, lat in poly.exterior.coords:
        coords.append((lat, lon))
    return coords


def main():
    points = [STAVANGER, SANDNES, BRYNE, EGERSUND]
    center = (
        sum(p[0] for p in points) / len(points),
        sum(p[1] for p in points) / len(points),
    )
    fmap = folium.Map(location=center, zoom_start=9, tiles="OpenStreetMap")

    folium.Circle(
        location=STAVANGER,
        radius=RADIUS_M,
        color="blue",
        weight=2,
        fill=True,
        fill_color="blue",
        fill_opacity=0.15,
        popup="Stavanger sentrum (Torget) - 6,6 km",
    ).add_to(fmap)

    folium.Circle(
        location=SANDNES,
        radius=RADIUS_M,
        color="orange",
        weight=2,
        fill=True,
        fill_color="orange",
        fill_opacity=0.15,
        popup="Sandnes sentrum (Vågen) - 6,6 km",
    ).add_to(fmap)

    folium.Marker(
        location=STAVANGER,
        popup=folium.Popup("Torget i Stavanger", max_width=250),
        tooltip="Stavanger - Torget",
        icon=folium.Icon(color="blue", icon="info-sign"),
    ).add_to(fmap)

    folium.Marker(
        location=SANDNES,
        popup=folium.Popup("Vågen i Sandnes", max_width=250),
        tooltip="Sandnes - Vågen",
        icon=folium.Icon(color="orange", icon="info-sign"),
    ).add_to(fmap)

    folium.Circle(
        location=BRYNE,
        radius=RADIUS_M,
        color="purple",
        weight=2,
        fill=True,
        fill_color="purple",
        fill_opacity=0.15,
        popup="Bryne sentrum - 6,6 km",
    ).add_to(fmap)

    folium.Marker(
        location=BRYNE,
        popup=folium.Popup("Bryne sentrum", max_width=250),
        tooltip="Bryne",
        icon=folium.Icon(color="purple", icon="info-sign"),
    ).add_to(fmap)

    folium.Circle(
        location=EGERSUND,
        radius=RADIUS_M,
        color="red",
        weight=2,
        fill=True,
        fill_color="red",
        fill_opacity=0.15,
        popup="Egersund sentrum - 6,6 km",
    ).add_to(fmap)

    folium.Marker(
        location=EGERSUND,
        popup=folium.Popup("Egersund sentrum", max_width=250),
        tooltip="Egersund",
        icon=folium.Icon(color="red", icon="info-sign"),
    ).add_to(fmap)

    overlap_poly = build_overlap_polygon()
    if not overlap_poly.is_empty:
        coords = polygon_to_latlon_coords(overlap_poly)
        folium.Polygon(
            locations=coords,
            color="green",
            weight=2,
            fill=True,
            fill_color="green",
            fill_opacity=0.35,
            popup="Overlappssone mellom Stavanger og Sandnes",
        ).add_to(fmap)

        centroid = overlap_poly.centroid
        folium.Marker(
            location=(centroid.y, centroid.x),
            popup=folium.Popup(
                "Overlappssone: Hillevåg / Jåttå / Forus", max_width=300
            ),
            tooltip="Overlappssone",
            icon=folium.Icon(color="green", icon="star"),
        ).add_to(fmap)

    legend_html = """
    <div style="
        position: fixed;
        bottom: 30px; left: 30px;
        z-index: 9999;
        background-color: white;
        padding: 12px 14px;
        border: 2px solid #888;
        border-radius: 6px;
        font-family: Arial, sans-serif;
        font-size: 13px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.25);
    ">
      <div style="font-weight: bold; margin-bottom: 6px;">Tegnforklaring</div>
      <div style="display:flex; align-items:center; margin: 3px 0;">
        <span style="display:inline-block; width:14px; height:14px;
                     background:#3388ff; opacity:0.6;
                     border:2px solid blue; margin-right:8px;"></span>
        Stavanger - 6,6 km fra Torget
      </div>
      <div style="display:flex; align-items:center; margin: 3px 0;">
        <span style="display:inline-block; width:14px; height:14px;
                     background:orange; opacity:0.6;
                     border:2px solid darkorange; margin-right:8px;"></span>
        Sandnes - 6,6 km fra Vågen
      </div>
      <div style="display:flex; align-items:center; margin: 3px 0;">
        <span style="display:inline-block; width:14px; height:14px;
                     background:green; opacity:0.5;
                     border:2px solid darkgreen; margin-right:8px;"></span>
        Overlappssone (Hillevåg / Jåttå / Forus)
      </div>
      <div style="display:flex; align-items:center; margin: 3px 0;">
        <span style="display:inline-block; width:14px; height:14px;
                     background:purple; opacity:0.6;
                     border:2px solid #6a006a; margin-right:8px;"></span>
        Bryne - 6,6 km fra sentrum
      </div>
      <div style="display:flex; align-items:center; margin: 3px 0;">
        <span style="display:inline-block; width:14px; height:14px;
                     background:red; opacity:0.6;
                     border:2px solid darkred; margin-right:8px;"></span>
        Egersund - 6,6 km fra sentrum
      </div>
    </div>
    """
    fmap.get_root().html.add_child(folium.Element(legend_html))

    output_path = Path(__file__).resolve().parent / "stavanger_sandnes_kart.html"
    fmap.save(str(output_path))
    print(f"Kart lagret: {output_path}")

    webbrowser.open(output_path.as_uri())


if __name__ == "__main__":
    main()
