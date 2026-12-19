import pandas as pd
from read import old_data
weather = pd.read_csv("data/weather.csv" , parse_dates=["time"])
df= pd.read_csv("data/station_aqi.csv", parse_dates=["time"])
df["aqi_lag24"] = df["AQI"].shift(24)
df["aqi_lag168"] = df["AQI"].shift(168)
df["month"]= df["time"].dt.month
df["hour"]= df["time"].dt.hour
df["target_24h"] = df["AQI"].shift(-24)
df["target_48h"] = df["AQI"].shift(-48)
df["target_72h"] = df["AQI"].shift(-72)

# The newest row, for the live forecast. It has no answer (target) yet, so take it before dropna.
latest = df.dropna(subset=["AQI", "aqi_lag24", "aqi_lag168"]).tail(1).merge(weather, on="time", how="left")
df = df.dropna(subset=["AQI", "aqi_lag24", "aqi_lag168", "target_24h"])
df = pd.concat([df, old_data[["time", "AQI", "aqi_lag24", "aqi_lag168", "month", "hour", "target_24h", "target_48h", "target_72h", "last_1h", "last_3h", "last_6h", "last_12h"]]], ignore_index=True).sort_values("time").reset_index(drop=True)
df = df.merge(weather , on="time" , how="left")
df.to_csv('data/final_aqi.csv' , index=False)
train  = df
test = df[df["time"]>="2026-01-01"]
# Baseline: guess that tomorrow's AQI is the same as today's.
# The error is how far off that guess is, on average, in AQI points.
baseline_error = (test["target_24h"] - test["AQI"]).abs().mean()