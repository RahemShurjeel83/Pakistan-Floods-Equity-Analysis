import geopandas as gpd
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import norm
from statsmodels.genmod.families import Binomial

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

# Extra check, added after the main results were known.
# Exposure is a share from 0 to 1, but a straight line can go below 0.
# A fractional logit always predicts between 0 and 1.
report += f"\nDistricts with under 1% exposed: {(data['exposed_pct'] < 1).sum()}\n"
for name, formula in models.items():
    linear = smf.ols(formula, data=data).fit()
    formula = formula.replace("exposed_pct", "exposed_share")
    model = smf.glm(formula, data=data, family=Binomial())
    result = model.fit()

    # HC3 by hand: for this model statsmodels accepts "HC3" but calculates HC0
    x = model.exog
    fitted = np.asarray(result.fittedvalues)
    weight = fitted * (1 - fitted)
    bread = np.linalg.inv(x.T @ (x * weight[:, None]))
    leverage = weight * ((x @ bread) * x).sum(axis=1)  # pull of each district
    error = (data["exposed_share"].to_numpy() - fitted) / (1 - leverage)
    scores = x * error[:, None]
    std_err = np.sqrt(np.diag(bread @ (scores.T @ scores) @ bread))

    table = pd.DataFrame({"coef": result.params, "std err": std_err})
    table["p"] = 2 * norm.sf(abs(table["coef"] / table["std err"]))
    table["low 95%"] = table["coef"] - norm.ppf(0.975) * table["std err"]
    table["high 95%"] = table["coef"] + norm.ppf(0.975) * table["std err"]
    report += (f"\n===== {name}, extra check, fractional logit, HC3 errors: "
               f"{formula} =====\n{table.round(4).to_string()}\n"
               f"Negative predictions: linear model {(linear.fittedvalues < 0).sum()}"
               f" of {len(data)}, fractional logit {(fitted < 0).sum()}\n")

print(report)
with open("outputs/regression.txt", "w") as file:
    file.write(report)