import pandas as pd
import statsmodels.formula.api as smf

data = pd.read_csv("data/processed/districts.csv")
data = data.dropna(subset=["exposed_share", "mpi", "rainfall_mm"])

data["exposed_pct"] = data["exposed_share"] * 100  # share -> percent
data["mpi_10"] = data["mpi"] * 10  # 1 unit = 0.1 higher poverty index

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
    # HC3: error estimates that allow for very uneven districts
    result = smf.ols(formula, data=data).fit(cov_type="HC3")
    report += f"\n===== {name}: {formula} =====\n{result.summary()}\n"

print(report)
with open("outputs/regression.txt", "w") as file:
    file.write(report)