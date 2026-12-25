import pandas as pd

from cleaning import combine_districts, to_number
from names import key

# Poverty: one row per district, with the Karachi districts combined
poverty = pd.read_csv("data/processed/poverty.csv")
poverty["key"] = poverty["district"].map(key)
poverty = combine_districts(poverty)

# Flood: columns by position (name, flood area, population, exposed)
flood = pd.read_excel("data/raw/unosat_flood_jul_aug_2022.xlsx",
                      sheet_name="Statistics the whole country")
flood = flood.iloc[:, [0, 2, 3, 4]]
flood.columns = ["name", "flood_km2", "population", "exposed"]
flood["key"] = flood["name"].map(key)
numeric = ["flood_km2", "population", "exposed"]
for col in numeric:
    number = to_number(flood[col])
    bad = flood[number.isna() & flood[col].notna()]
    if len(bad):
        print(f"\nNot a number in {col}:")
        print(bad[["name", col]].to_string(index=False))
    flood[col] = number

# min_count=1: an empty value stays empty instead of becoming 0
flood = flood.groupby("key", as_index=False)[numeric].sum(min_count=1)

# Rainfall: average where one district has several border shapes
rain = pd.read_csv("data/raw/rainfall_jul_aug_2022.csv")
rain["key"] = rain["district"].map(key)
rain = rain.groupby("key", as_index=False)["rainfall_mm"].mean()

# Report what is lost before merging
for label, other in [("flood", flood), ("rainfall", rain)]:
    lost = poverty.loc[~poverty["key"].isin(other["key"]), "district"]
    print(f"Not in {label} data:", list(lost))

merged = poverty.merge(flood, on="key").merge(rain, on="key")
merged["exposed_share"] = merged["exposed"] / merged["population"]
merged = merged.drop(columns="weight")
merged.to_csv("data/processed/districts.csv", index=False)
print("Poverty units after combining:", len(poverty))
print("In final table:", len(merged))