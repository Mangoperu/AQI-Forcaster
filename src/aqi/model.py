import os
import pandas as pd
import numpy as np
import joblib

from feature import train, test
features = ["AQI", "aqi_lag24", "aqi_lag168", "month", "hour","temperature", "humidity","rain" , "pressure" , "wind_speed",  "wind_direction",  "mixing_height", "last_6h","last_1h" , "last_3h" , "last_12h"]
corr = train[features + ["target_24h"]].corr()

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
# minleaf = [10 , 20 , 50 , 100 , 200 , 300]
# nestimators = [50 , 100 , 200 , 300 , 400 , 500]
# maxdepth = [5 , 10 , 15 , 20 , 25 , 30]
# bestparms= {}
# err = 36
# for leaf in minleaf:
#     for est in nestimators:
#         for depth in maxdepth:
#             model = RandomForestRegressor(n_estimators=est, random_state=42, min_samples_leaf=leaf, max_depth=depth, n_jobs=-1)
#             model.fit(train[features], train["target_24h"]-train["AQI"])
#             pred = model.predict(test[features])
#             error = mean_absolute_error(test["target_24h"]-test["AQI"], pred)
#             if error < err:
#                 err = error
#                 bestparms["leaf"] = leaf
#                 bestparms["est"] = est
#                 bestparms["depth"] = depth
# print(bestparms)

# Best settings for each forecast, found with tune.py (checked on 2023 and 2024).
settings = {
    "target_24h": {"min_samples_leaf": 50, "max_depth": None, "max_features": 0.6},
    "target_48h": {"min_samples_leaf": 50, "max_depth": None, "max_features": 0.3},
    "target_72h": {"min_samples_leaf": 100, "max_depth": 12, "max_features": 0.6},
}

# Make the folder for the saved models if it isn't there yet.
os.makedirs("model", exist_ok=True)

for pr in settings:
    # Use every row that has an answer for this target.
    tr = train.dropna(subset=[pr])
    te = test.dropna(subset=[pr])

    model = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1, **settings[pr])

    # The model learns the change in AQI, so add today's AQI to get the forecast.
    model.fit(tr[features], tr[pr]-tr["AQI"])
    pred = model.predict(te[features])
    print(pr, len(tr), "rows, error", mean_absolute_error(te[pr]-te["AQI"], pred))

    # compress=3 makes the file smaller.
    joblib.dump(model, "model/" + pr + ".joblib", compress=3)
