# Finds the best random forest settings for the 24, 48 and 72 hour forecasts.
#
# In Google Colab: upload tuning_data.csv, then run this file.
# On your own computer: uv run python src/aqi/tune.py
#
# tuning_data.csv stops at the end of 2024 on purpose. 2025 is our final test,
# so the settings must be picked without ever looking at it.
import os
import time
from itertools import product

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

FILE = "tuning_data.csv"
if not os.path.exists(FILE):
    FILE = "data/tuning_data.csv"

# Settings to try. Every combination is tested.
LEAVES = [50, 100, 200, 400]       # min_samples_leaf
DEPTHS = [8, 12, None]             # max_depth (None = no limit)
MAX_FEATURES = [0.3, 0.6, 1.0]     # share of the columns each split may look at
TREES = 60                         # fewer trees = faster. More never changes the winner much.

# The settings model.py uses now, to compare against.
CURRENT = (200, 10, 1.0)

TARGETS = ["target_24h", "target_48h", "target_72h"]
VALIDATION_YEARS = [2023, 2024]    # train on everything before, check on this year

df = pd.read_csv(FILE, parse_dates=["time"])
features = [c for c in df.columns if c != "time" and c not in TARGETS]
print(len(df), "rows,", len(features), "features")


def average_error(target, leaf, depth, max_features):
    data = df.dropna(subset=[target])
    errors = []
    for year in VALIDATION_YEARS:
        start = pd.Timestamp(year, 1, 1)
        # Stop training 3 days early, so no training answer comes from the check year.
        train = data[data["time"] < start - pd.Timedelta(days=3)]
        check = data[data["time"].dt.year == year]
        model = RandomForestRegressor(
            n_estimators=TREES, min_samples_leaf=leaf, max_depth=depth,
            max_features=max_features, random_state=42, n_jobs=-1,
        )
        # Same as model.py: learn the change in AQI, not the AQI itself.
        model.fit(train[features], train[target] - train["AQI"])
        change = model.predict(check[features])
        errors.append(mean_absolute_error(check[target] - check["AQI"], change))
    return sum(errors) / len(errors)


combos = [CURRENT] + list(product(LEAVES, DEPTHS, MAX_FEATURES))
total = len(combos) * len(TARGETS)
results = []
begin = time.time()

for target in TARGETS:
    for leaf, depth, max_features in combos:
        error = average_error(target, leaf, depth, max_features)
        results.append([target, leaf, depth, max_features, error])
        done = len(results)
        left = (time.time() - begin) / done * (total - done) / 60
        print(f"{done}/{total} {target} leaf={leaf} depth={depth} "
              f"max_features={max_features} error={error:.2f} (about {left:.0f} min left)", flush=True)
        # Save after every step, so nothing is lost if Colab disconnects.
        pd.DataFrame(results, columns=["target", "min_samples_leaf", "max_depth", "max_features", "error"]
                     ).to_csv("tuning_results.csv", index=False)

print("\n===== BEST SETTINGS =====")
for target in TARGETS:
    rows = [r for r in results if r[0] == target]
    best = min(rows, key=lambda r: r[4])
    print(f"{target}: min_samples_leaf={best[1]}, max_depth={best[2]}, max_features={best[3]}"
          f" -> error {best[4]:.2f} (current settings: {rows[0][4]:.2f})")
