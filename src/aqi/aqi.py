import pandas as pd

df = pd.read_csv("data.csv", parse_dates=["time"])

# Convert CO to mg/m³ for CPCB
df["co_mg_m3"] = df["carbon_monoxide"] / 1000

# CPCB averaging: 24 hours for these pollutants...
POLLUTANTS_24H = ["pm10", "pm2_5", "nitrogen_dioxide", "sulphur_dioxide"]
# ...and 8 hours for these.
POLLUTANTS_8H = ["co_mg_m3", "ozone"]

# CPCB needs at least 16 of 24 hours of data.
for pollutant in POLLUTANTS_24H:
    df[pollutant + "_24h"] = df[pollutant].rolling(window=24, min_periods=16).mean()

# CPCB gives no number for 8-hour windows in our notes. Using the same
# two-thirds rule: 2/3 of 8 is 5.33, rounded up to 6 so we never accept less.
for pollutant in POLLUTANTS_8H:
    df[pollutant + "_8h"] = df[pollutant].rolling(window=8, min_periods=6).mean()

# Test: row 23 of the 24-hour average must equal the mean of the first 24 hours.
print("By hand: ", df["pm2_5"].head(24).mean())
print("Rolling: ", df["pm2_5_24h"].iloc[23])

# Look at the first rows of one average column.
print(df[["time", "pm2_5", "pm2_5_24h"]].head(25))
