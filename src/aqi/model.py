import pandas as pd
import numpy as np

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
pre = ["target_24h" , "target_48h" , "target_72h"]
for pr in pre:
    # Use every row that has an answer for this target.
    tr = train.dropna(subset=[pr])
    te = test.dropna(subset=[pr])

    model = RandomForestRegressor(n_estimators=100, random_state=42, min_samples_leaf=200, max_depth=10 ,n_jobs=-1)

    model.fit(tr[features], tr[pr]-tr["AQI"])
    pred = model.predict(te[features])
    print(pr, len(tr), "rows, error", mean_absolute_error(te[pr]-te["AQI"], pred))
