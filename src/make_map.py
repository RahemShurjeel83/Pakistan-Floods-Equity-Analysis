import shutil

import folium
import geopandas as gpd
import pandas as pd

from names import key

data = pd.read_csv("data/processed/districts.csv")
data["exposed_pct"] = data["exposed_share"] * 100

# Priority = in the poorest third AND in the most exposed third
poor = data["headcount_pct"] >= data["headcount_pct"].quantile(2 / 3)
flooded = data["exposed_pct"] >= data["exposed_pct"].quantile(2 / 3)
data["group"] = "Neither"
data.loc[poor, "group"] = "Very poor"
data.loc[flooded, "group"] = "Heavily exposed"
data.loc[poor & flooded, "group"] = "PRIORITY"

columns = ["province", "district", "headcount_pct", "exposed_pct", "rainfall_mm"]
priority = data[data["group"] == "PRIORITY"][columns]
priority = priority.sort_values("exposed_pct", ascending=False).round(1)
priority.to_csv("outputs/priority_districts.csv", index=False)
print(priority.to_string(index=False))
print("Priority districts:", len(priority))

# Map
borders = gpd.read_file("data/raw/boundaries/pak_admin3.geojson")
borders = borders[["adm3_name", "geometry"]].copy()
borders["geometry"] = borders.geometry.simplify(0.01)  # smaller file
borders["key"] = borders["adm3_name"].map(key)
shapes = borders.merge(data[["key", "group"] + columns[2:]], on="key", how="left")
shapes["group"] = shapes["group"].fillna("No data")
shapes = shapes.round(1)

colours = {"PRIORITY": "#d7191c", "Very poor": "#fdae61",
           "Heavily exposed": "#2c7bb6", "Neither": "#dddddd",
           "No data": "#ffffff"}

pakistan = folium.Map(location=[30, 69], zoom_start=5, tiles=None)
folium.GeoJson(
    shapes,
    style_function=lambda f: {
        "fillColor": colours[f["properties"]["group"]],
        "color": "#555555", "weight": 0.5, "fillOpacity": 0.8},
    tooltip=folium.GeoJsonTooltip(
        fields=["adm3_name", "group", "headcount_pct", "exposed_pct", "rainfall_mm"],
        aliases=["District", "Group", "Poor (%)", "Exposed (%)", "Rain (mm)"]),
).add_to(pakistan)

# Each square has a border, so the white one shows on the white box
legend = "".join('<div><span style="display:inline-block;width:10px;height:10px;'
                 f'border:1px solid #555555;background:{c}"></span> {g}</div>'
                 for g, c in colours.items())
pakistan.get_root().html.add_child(folium.Element(
    '<div style="position:fixed;bottom:30px;left:30px;z-index:999;'
    f'background:white;padding:10px;border:1px solid grey">{legend}</div>'))
pakistan.save("outputs/flood_map.html")
# docs/index.html is the published web page, so keep it the same as the map
shutil.copy("outputs/flood_map.html", "docs/index.html")