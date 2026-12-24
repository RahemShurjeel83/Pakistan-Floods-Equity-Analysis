import pandas as pd

from names import key

# Poverty: combine rows sharing a key, weighted by population
poverty = pd.read_csv("data/processed/poverty.csv")
poverty["key"] = poverty["district"].map(key)
for col in ["mpi", "headcount_pct"]:
    poverty[col] = poverty[col] * poverty["population_share"]
poverty = poverty.groupby("key", as_index=False).agg(
    district=("district", "first"), province=("province", "first"),
    mpi=("mpi", "sum"), headcount_pct=("headcount_pct", "sum"),
    weight=("population_share", "sum"))
poverty["mpi"] /= poverty["weight"]
poverty["headcount_pct"] /= poverty["weight"]
poverty.loc[poverty["key"] == "karachi", "district"] = "Karachi"

# Flood: columns by position (name, flood area, population, exposed)
flood = pd.read_excel("data/raw/unosat_flood_jul_aug_2022.xlsx",
                      sheet_name="Statistics the whole country")
flood = flood.iloc[:, [0, 2, 3, 4]]
flood.columns = ["name", "flood_km2", "population", "exposed"]
flood["key"] = flood["name"].map(key)
numeric = ["flood_km2", "population", "exposed"]
for col in numeric:
    text = flood[col].astype(str).str.replace(",", "").str.strip()
    text = text.str.replace(r"^[-–—−]$", "0", regex=True)  # dash = no flood detected
    number = pd.to_numeric(text, errors="coerce")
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