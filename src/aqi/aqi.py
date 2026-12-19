import pandas as pd

# Real sensor data from station.py. CO is already in mg/m³, so no converting.
df = pd.read_csv("data/station_hourly.csv", parse_dates=["time"])
df2 = pd.read_csv('data/final_data.csv' , parse_dates=['time'])
df = pd.concat([df , df2])
df = df.set_index("time").asfreq("h").reset_index()  # an empty row for every missing hour

# CPCB averaging: 24 hours for these pollutants...
POLLUTANTS_24H = ["pm10", "pm2_5", "nitrogen_dioxide", "sulphur_dioxide"]
# ...and 8 hours for these.
POLLUTANTS_8H = ["co_mg_m3", "ozone"]

# Clean impossible values: the model sometimes gives tiny negative amounts
# (e.g. ozone = -3). Real air can't have less than zero of a gas, so we set
# them to 0. data/station_hourly.csv on disk is not changed, only this copy in memory.
for pollutant in POLLUTANTS_24H + POLLUTANTS_8H:
    df[pollutant] = df[pollutant].clip(lower=0)

for pollutant in POLLUTANTS_24H:
    df[pollutant + "_24h"] = df[pollutant].rolling(window=24, min_periods=16).mean()


for pollutant in POLLUTANTS_8H:
    df[pollutant + "_8h"] = df[pollutant].rolling(window=8, min_periods=6).mean()



#calculate AQI for each pollutant based on the CPCB bands. The bands are defined as tuples of (low_pollution, high_pollution, low_aqi, high_aqi).
PM10_BANDS = [
    (0, 50, 0, 50),          # Good
    (50, 100, 50, 100),      # Satisfactory
    (100, 250, 100, 200),    # Moderate
    (250, 350, 200, 300),    # Poor
    (350, 430, 300, 400),    # Very Poor
    (430, 510, 400, 500),    # Severe
]

PM2_5_BANDS = [
    (0, 30, 0, 50),
    (30, 60, 50, 100),
    (60, 90, 100, 200),
    (90, 120, 200, 300),
    (120, 250, 300, 400),
    (250, 380, 400, 500),
]

NO2_BANDS = [
    (0, 40, 0, 50),
    (40, 80, 50, 100),
    (80, 180, 100, 200),
    (180, 280, 200, 300),
    (280, 400, 300, 400),
    (400, 520, 400, 500),
]

SO2_BANDS = [
    (0, 40, 0, 50),
    (40, 80, 50, 100),
    (80, 380, 100, 200),
    (380, 800, 200, 300),
    (800, 1600, 300, 400),
    (1600, 2400, 400, 500),
]

CO_BANDS = [               # mg/m³, so use the converted CO column
    (0, 1, 0, 50),
    (1, 2, 50, 100),
    (2, 10, 100, 200),
    (10, 17, 200, 300),
    (17, 34, 300, 400),
    (34, 51, 400, 500),
]

O3_BANDS = [
    (0, 50, 0, 50),
    (50, 100, 50, 100),
    (100, 168, 100, 200),
    (168, 208, 200, 300),
    (208, 748, 300, 400),
    (748, 1028, 400, 500),
]

# Turns one column of pollution values into AQI, using a band table.
def to_aqi(values, bands):
    # Start with "empty number" (NaN), so the column is a number column.
    result = pd.Series(float("nan"), index=values.index)
    for low_pollution, high_pollution, low_aqi, high_aqi in bands:
        mask = (values >= low_pollution) & (values < high_pollution)
        result[mask] = (
            (values[mask] - low_pollution)
            / (high_pollution - low_pollution)
            * (high_aqi - low_aqi)
            + low_aqi
        )

    top_of_table = bands[-1][1]
    result[values >= top_of_table] = 500
    return result


for pollutant, bands in [
    ("pm10_24h", PM10_BANDS),
    ("pm2_5_24h", PM2_5_BANDS),
    ("nitrogen_dioxide_24h", NO2_BANDS),
    ("sulphur_dioxide_24h", SO2_BANDS),
    ("co_mg_m3_8h", CO_BANDS),
    ("ozone_8h", O3_BANDS),
]:
    df[pollutant + "_aqi"] = to_aqi(df[pollutant], bands)

aqi_columns = [col for col in df.columns if col.endswith("_aqi")]

df["AQI"] = df[aqi_columns].max(axis=1)
has_pm = df[[ "pm2_5_24h_aqi", "pm10_24h_aqi"]].notna().any(axis=1)
enough = df[aqi_columns].notna().sum(axis=1) >= 3
# CPCB rule: no AQI unless there are 3+ pollutants and one of them is PM2.5 or PM10.
df.loc[~(has_pm & enough), "AQI"] = float("nan")

has_aqi = df["AQI"].notna()
df.loc[has_aqi, "prominent_pollutant"] = (
    df.loc[has_aqi, aqi_columns].idxmax(axis=1).str.replace("_aqi", "")
)
df["AQI"] = df["AQI"].round().astype("Int64") 

# AQI of every single hour (no 24-hour average), then its average over the last
# 1, 3, 6 and 12 hours. This shows recent changes that the slow 24-hour AQI hides.
hourly = pd.concat([
    to_aqi(df["pm2_5"], PM2_5_BANDS),
    to_aqi(df["pm10"], PM10_BANDS),
], axis=1).max(axis=1)
df["last_1h"] = hourly.rolling(window=1, min_periods=1).mean()
df["last_3h"] = hourly.rolling(window=3, min_periods=1).mean()
df["last_6h"] = hourly.rolling(window=6, min_periods=3).mean()
df["last_12h"] = hourly.rolling(window=12, min_periods=6).mean()

df[["time" ,"AQI" , "prominent_pollutant", "last_1h", "last_3h", "last_6h", "last_12h"]].to_csv("data/station_aqi.csv", index=False)





