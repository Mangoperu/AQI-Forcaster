import pandas as pd

df= pd.read_csv("data/station_aqi.csv", parse_dates=["time"])
df["aqi_lag24"] = df["AQI"].shift(24)
df["aqi_lag168"] = df["AQI"].shift(168)
df["month"]= df["time"].dt.month
df["hour"]= df["time"].dt.hour
df["target_24h"] = df["AQI"].shift(-24)
df = df.dropna()
print(len(df))
train  = df[df["time"]<"2025-01-01"]
test = df[df["time"]>="2025-01-01"]
print(len(train), len(test))

# Baseline: guess that tomorrow's AQI is the same as today's.
# The error is how far off that guess is, on average, in AQI points.
baseline_error = (test["target_24h"] - test["AQI"]).abs().mean()
print("Baseline error:", baseline_error)
print(train.head())