import geopandas as gpd
import pandas as pd
import statsmodels.formula.api as smf

from names import key

data = pd.read_csv("data/processed/districts.csv")
data = data.dropna(subset=["exposed_share", "mpi", "rainfall_mm"])

data["exposed_pct"] = data["exposed_share"] * 100  # share -> percent
data["mpi_10"] = data["mpi"] * 10  # 1 unit = 0.1 higher poverty index

# Division (admin 2) of each district, used to group the errors below
borders = gpd.read_file("data/raw/boundaries/pak_admin3.geojson")
borders["key"] = borders["adm3_name"].map(key)
divisions = borders.groupby("key")["adm2_name"].first()
data["division"] = data["key"].map(divisions)
if data["division"].isna().any():
    raise ValueError("Some districts have no division")
print("Divisions:", data["division"].nunique())

columns = ["exposed_pct", "mpi", "rainfall_mm"]
# pearson: straight-line link; spearman: rank link, less hurt by outliers
for method in ["pearson", "spearman"]:
    table = data[columns].corr(method=method).round(3)
    table.to_csv(f"outputs/correlation_{method}.csv")
    print(f"\n{method.title()} correlation\n{table}")

models = {
    "Model 1": "exposed_pct ~ mpi_10 + rainfall_mm",
    "Model 2": "exposed_pct ~ mpi_10 + rainfall_mm + C(province)",
}
report = ""
for name, formula in models.items():
    model = smf.ols(formula, data=data)
    # HC3: allows for very uneven districts, but treats them as independent
    # Clustered: also allows districts in one division to be alike
    groups = data["division"].astype("category").cat.codes
    results = {
        "HC3 errors": model.fit(cov_type="HC3"),
        "errors clustered by division": model.fit(
            cov_type="cluster", cov_kwds={"groups": groups}),
    }
    for errors, result in results.items():
        report += (f"\n===== {name}, {errors}: {formula} =====\n"
                   f"{result.summary()}\n")

print(report)
with open("outputs/regression.txt", "w") as file:
    file.write(report)