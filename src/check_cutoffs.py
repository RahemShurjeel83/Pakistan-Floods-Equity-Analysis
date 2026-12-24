import pandas as pd

data = pd.read_csv("data/processed/districts.csv")


def priority(measure, top):
    # Districts in the top share on BOTH poverty and exposure
    poor = data[measure] >= data[measure].quantile(1 - top)
    flooded = data["exposed_share"] >= data["exposed_share"].quantile(1 - top)
    return set(data.loc[poor & flooded, "district"])


main = priority("headcount_pct", 1 / 3)
tests = {
    "Stricter (top quarter)": priority("headcount_pct", 1 / 4),
    "Looser (top half)": priority("headcount_pct", 1 / 2),
    "Poverty index instead": priority("mpi", 1 / 3),
}

print("Main list:", len(main))
for label, found in tests.items():
    print(f"\n{label}: {len(found)} districts")
    print("  Kept from main list:", len(main & found))
    print("  Dropped:", sorted(main - found))

stable = main.intersection(*tests.values())
print(f"\nOn every list ({len(stable)}):", sorted(stable))
pd.Series(sorted(stable), name="district").to_csv(
    "outputs/stable_priority.csv", index=False)