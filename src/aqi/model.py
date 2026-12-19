import os
import pandas as pd
import numpy as np
import joblib

from feature import train, test
features = ["AQI", "aqi_lag24", "aqi_lag168", "month", "hour","temperature", "humidity","rain" , "pressure" , "wind_speed",  "wind_direction",  "mixing_height", "last_6h","last_1h" , "last_3h" , "last_12h"]
corr = train[features + ["target_24h"]].corr()

from lightgbm import LGBMRegressor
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

# Best boosting settings for each forecast (checked on 2023, 2024 and 2025).

settings = {
    "target_24h": {"n_estimators": 1300, "learning_rate": 0.05, "num_leaves": 7, "min_child_samples": 200,
                   "subsample": 0.4, "colsample_bytree": 1.0, "reg_lambda": 10},
    "target_48h": {"n_estimators": 450, "learning_rate": 0.03, "num_leaves": 15, "min_child_samples": 50,
                   "subsample": 0.1, "colsample_bytree": 0.7, "reg_lambda": 50},
    "target_72h": {"n_estimators": 1300, "learning_rate": 0.02, "num_leaves": 7, "min_child_samples": 50,
                   "subsample": 0.1, "colsample_bytree": 1.0, "reg_lambda": 50},
}

# Make the folder for the saved models if it isn't there yet.
os.makedirs("model", exist_ok=True)

for pr in settings:
    # Use every row that has an answer for this target.
    tr = train.dropna(subset=[pr])
    # te = test.dropna(subset=[pr])


    model = LGBMRegressor(objective="l1", subsample_freq=1, random_state=42,
                          n_jobs=-1, verbose=-1, **settings[pr])

    # The model learns the change in AQI, so add today's AQI to get the forecast.
    model.fit(tr[features], tr[pr]-tr["AQI"])
    # pred = model.predict(te[features])
    # print(pr, len(tr), "rows, error", mean_absolute_error(te[pr]-te["AQI"], pred))

    # compress=3 makes the file smaller.
    joblib.dump(model, "model/" + pr + ".joblib", compress=3)
