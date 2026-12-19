import pandas as pd 
df = pd.read_csv("data/aqi_2017-2023.csv", header=None, names=["day"] + list(range(24)))
is_month = df["day"].str.contains("-", na=False)
df["month"] = df["day"].where(is_month).ffill()

df = df[df["day"].str.isdigit() == True]

df = df.melt(id_vars=["month", "day"], var_name="hour", value_name="AQI")
date = pd.to_datetime(df["day"] + "-" + df["month"], format="%d-%B-%Y")
df["time"] = date + pd.to_timedelta(df["hour"].astype(int), unit="h")
df["AQI"] = pd.to_numeric(df["AQI"])
df = df[["time", "AQI"]].sort_values("time").reset_index(drop=True)
df = df.set_index("time").asfreq("h").reset_index()

# Average AQI over the last 1, 3, 6 and 12 hours. Must come before the 24-hour
# smoothing below, because that replaces the hourly values.
df["last_1h"] = df["AQI"].rolling(window=1, min_periods=1).mean()
df["last_3h"] = df["AQI"].rolling(window=3, min_periods=1).mean()
df["last_6h"] = df["AQI"].rolling(window=6, min_periods=3).mean()
df["last_12h"] = df["AQI"].rolling(window=12, min_periods=6).mean()

df["AQI"] = df["AQI"].rolling(window=24, min_periods=16).mean()
df["aqi_lag24"] = df["AQI"].shift(24)
df["aqi_lag168"] = df["AQI"].shift(168)
df["month"]= df["time"].dt.month
df["hour"]= df["time"].dt.hour
df["target_24h"] = df["AQI"].shift(-24)
df["target_48h"] = df["AQI"].shift(-48)
df["target_72h"] = df["AQI"].shift(-72)
df = df.dropna(subset=["AQI", "aqi_lag24", "aqi_lag168", "target_24h"])
old_data = df

