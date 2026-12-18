import pandas as pd


df = pd.read_csv("data/opencity.csv", parse_dates=["Timestamp"])


df["Timestamp"] = df["Timestamp"].dt.tz_localize(None)


print(len(df))
df.dropna(subset=["Timestamp"], inplace=True)
print(len(df))
print(df.columns)
columns = ['Timestamp',
       'PM2.5 (µg/m³)', 'PM10 (µg/m³)','NO2 (µg/m³)','SO2 (µg/m³)', 'CO (mg/m³)',
       'Ozone (µg/m³)']
df= df[columns]

df = df.rename(columns={
    "Timestamp": "time",
    "PM2.5 (µg/m³)": "pm2_5",
    "PM10 (µg/m³)": "pm10",
    "NO2 (µg/m³)": "nitrogen_dioxide",
    "SO2 (µg/m³)": "sulphur_dioxide",
    "CO (mg/m³)": "co_mg_m3",
    "Ozone (µg/m³)": "ozone",
})
df = df.resample("h", on="time").mean()

# resample made time the row label; turn it back into a normal column, then save.
df = df.reset_index()
df.to_csv("data/station_hourly.csv", index=False)
