import pandas as pd

df = pd.read_csv("data.csv", parse_dates=["time"])

# Convert CO to mg/m³ for CPCB
df["co_mg_m3"] = df["carbon_monoxide"] / 1000

# CPCB averaging: 24 hours for these pollutants...
POLLUTANTS_24H = ["pm10", "pm2_5", "nitrogen_dioxide", "sulphur_dioxide"]
# ...and 8 hours for these.
POLLUTANTS_8H = ["co_mg_m3", "ozone"]

# Clean impossible values: the model sometimes gives tiny negative amounts
# (e.g. ozone = -3). Real air can't have less than zero of a gas, so we set
# them to 0. data.csv on disk is not changed, only this copy in memory.
for pollutant in POLLUTANTS_24H + POLLUTANTS_8H:
    df[pollutant] = df[pollutant].clip(lower=0)

for pollutant in POLLUTANTS_24H:
    df[pollutant + "_24h"] = df[pollutant].rolling(window=24, min_periods=16).mean()


for pollutant in POLLUTANTS_8H:
    df[pollutant + "_8h"] = df[pollutant].rolling(window=8, min_periods=6).mean()




# ---------------------------------------------------------------------------
# Step 4: sub-index (each pollutant's own AQI score)
# ---------------------------------------------------------------------------

# Each band is: (lowest pollution, highest pollution, lowest AQI, highest AQI).
#
# CPCB writes bands as 0-30, 31-60, 61-90 ... which leaves small gaps
# (what is 60.5?). Here each band starts where the one before ends
# (0-30, 30-60, 60-90 ...), so there are no gaps. The answer changes by
# less than 1 AQI point.
#
# CPCB's top band ("250+" for PM2.5) has no upper edge, so the formula can't
# run. The upper edges of the last band (380 for PM2.5, etc.) come from a
# popular open-source CPCB calculator, not from CPCB itself. Check them
# against the official CPCB PDF.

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

for pollutant, bands in [
    ("pm10_24h", PM10_BANDS),
    ("pm2_5_24h", PM2_5_BANDS),
    ("nitrogen_dioxide_24h", NO2_BANDS),
    ("sulphur_dioxide_24h", SO2_BANDS),
    ("co_mg_m3_8h", CO_BANDS),
    ("ozone_8h", O3_BANDS),
]:
    # Start with "empty number" (NaN), so the column is a number column.
    df[pollutant + "_aqi"] = float("nan")
    for low_pollution, high_pollution, low_aqi, high_aqi in bands:
        mask = (df[pollutant] >= low_pollution) & (df[pollutant] < high_pollution)
        df.loc[mask, pollutant + "_aqi"] = (
            (df.loc[mask, pollutant] - low_pollution)
            / (high_pollution - low_pollution)
            * (high_aqi - low_aqi)
            + low_aqi
        )

    top_of_table = bands[-1][1]
    df.loc[df[pollutant] >= top_of_table, pollutant + "_aqi"] = 500

aqi_columns = [col for col in df.columns if col.endswith("_aqi")]

df["AQI"] = df[aqi_columns].max(axis=1)
has_aqi = df["AQI"].notna()
df.loc[has_aqi, "prominent_pollutant"] = (
    df.loc[has_aqi, aqi_columns].idxmax(axis=1).str.replace("_aqi", "")
)

# Test: a winter day we checked by hand (expect about 192.65, pm2_5_24h).
print(df.loc[df["time"] == "2025-11-15 12:00", ["time", "AQI", "prominent_pollutant"]])

# How often is each pollutant the worst one?
print(df["prominent_pollutant"].value_counts())

