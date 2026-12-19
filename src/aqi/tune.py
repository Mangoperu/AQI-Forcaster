# Finds the best random forest settings for the 24, 48 and 72 hour forecasts.
#
# Run it with: uv run python src/aqi/tune.py   (run feature.py first)
#
# It uses walk-forward validation: train on the past, check on the next year,
# then move one year forward and do it again.
# 2026 is our final test, so the settings are picked without ever looking at it.
#
# Round 1: try many random mixes of settings, with small forests (fast).
# Round 2: test the best few again with big forests (slow, but more exact).
import random
import time
from itertools import product

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

FILE = "data/final_aqi.csv"

# All the values to choose from.
LEAVES = [3, 5, 10, 15, 20, 30, 50, 75, 100, 150, 200, 300]      # min_samples_leaf
DEPTHS = [6, 8, 10, 12, 15, 20, 30, None]                        # max_depth (None = no limit)
MAX_FEATURES = [0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.85, 1.0]   # share of the columns each split may look at
MAX_SAMPLES = [0.1, 0.2, 0.35, 0.5, 0.75, None]                  # share of the rows each tree gets (None = all)

TRIES = 120          # random mixes tried for each forecast in round 1
FINALISTS = 8        # how many go to round 2
SMALL, BIG = 60, 200 # trees in round 1 and round 2

# The settings model.py uses now, to compare against.
CURRENT = {
    "target_24h": (50, None, 0.6, None),
    "target_48h": (50, None, 0.3, None),
    "target_72h": (100, 12, 0.6, None),
}
VALIDATION_YEARS = [2023, 2024, 2025]    # train on everything before, check on this year
NAMES = ["min_samples_leaf", "max_depth", "max_features", "max_samples"]

df = pd.read_csv(FILE, parse_dates=["time"])
df = df[df["time"] < "2026-01-01"]    # hide 2026
features = [c for c in df.columns if c not in list(CURRENT) + ["time", "prominent_pollutant"]]
print(len(df), "rows,", len(features), "features", flush=True)


def yearly_errors(target, settings, trees):
    data = df.dropna(subset=[target])
    errors = []
    for year in VALIDATION_YEARS:
        start = pd.Timestamp(year, 1, 1)
        # Stop training 3 days early, so no training answer comes from the check year.
        train = data[data["time"] < start - pd.Timedelta(days=3)]
        check = data[data["time"].dt.year == year]
        model = RandomForestRegressor(n_estimators=trees, random_state=42, n_jobs=10,
                                      **dict(zip(NAMES, settings)))
        # Same as model.py: learn the change in AQI, not the AQI itself.
        model.fit(train[features], train[target] - train["AQI"])
        change = model.predict(check[features])
        errors.append(mean_absolute_error(check[target] - check["AQI"], change))
    return errors


results = []
begin = time.time()


def test(round_number, target, settings, trees):
    errors = yearly_errors(target, settings, trees)
    error = sum(errors) / len(errors)
    results.append([round_number, target, *settings, error, *errors])
    # Save after every step, so nothing is lost if it stops early.
    columns = ["round", "target", *NAMES, "error"] + [f"error_{year}" for year in VALIDATION_YEARS]
    pd.DataFrame(results, columns=columns).to_csv("tuning_results.csv", index=False)
    print(f"{(time.time() - begin) / 60:.1f} min, round {round_number}, {target}, {settings}, error {error:.2f}", flush=True)
    return error


everything = list(product(LEAVES, DEPTHS, MAX_FEATURES, MAX_SAMPLES))
print(len(everything), "possible mixes,", TRIES, "tried for each forecast", flush=True)
random.seed(42)
best_settings = {}

for target, current in CURRENT.items():
    mixes = [current] + random.sample([m for m in everything if m != current], TRIES)
    scores = {mix: test(1, target, mix, SMALL) for mix in mixes}
    finalists = sorted(scores, key=scores.get)[:FINALISTS]
    if current not in finalists:
        finalists.append(current)
    final_scores = {mix: test(2, target, mix, BIG) for mix in finalists}
    best = min(final_scores, key=final_scores.get)
    best_settings[target] = (best, final_scores[best], final_scores[current])

print("\n===== BEST SETTINGS =====")
for target, (best, error, now) in best_settings.items():
    print(target, dict(zip(NAMES, best)), f"-> error {error:.2f} (current settings: {now:.2f})")
