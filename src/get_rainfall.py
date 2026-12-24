import time

import geopandas as gpd
import pandas as pd
import requests

URL = "https://archive-api.open-meteo.com/v1/archive"

districts = gpd.read_file("data/raw/boundaries/pak_admin3.geojson")
rows = []

for number, district in enumerate(districts.itertuples(), start=1):
    # A point guaranteed to lie inside the district's shape
    point = district.geometry.representative_point()

    params = {
        "latitude": point.y,
        "longitude": point.x,
        "start_date": "2022-07-01",  # same period as the flood data
        "end_date": "2022-08-31",
        "daily": "precipitation_sum",
        "timezone": "Asia/Karachi",
    }

    response = requests.get(URL, params=params, timeout=60)
    while response.status_code == 429:  # too many requests: wait, retry
        print("Rate limit reached, waiting 60 seconds...")
        time.sleep(60)
        response = requests.get(URL, params=params, timeout=60)
    response.raise_for_status()

    daily = pd.Series(response.json()["daily"]["precipitation_sum"])

    rows.append({
        "pcode": district.adm3_pcode,
        "province": district.adm1_name,
        "district": district.adm3_name,
        "latitude": point.y,
        "longitude": point.x,
        "rainfall_mm": daily.sum(),
        "missing_days": int(daily.isna().sum()),
    })
    print(number, district.adm3_name, round(daily.sum(), 1))
    time.sleep(0.5)

result = pd.DataFrame(rows)
result.to_csv("data/raw/rainfall_jul_aug_2022.csv", index=False)
print("Saved", len(result), "districts")
print("Total missing days:", result["missing_days"].sum())