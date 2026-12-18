import matplotlib
from matplotlib import pyplot as plt
import pandas as pd

df = pd.read_csv("data/station_aqi.csv" , parse_dates=["time"])

df["month"] = df["time"].dt.month
df["year"] = df["time"].dt.year
df["hour"] = df["time"].dt.hour
df["day"] = df["time"].dt.day

#twok25 = df[df["year"] == 2025].groupby("month")["AQI"].mean()
#plt.bar(twok25.index, twok25.values)
#plt.show()
#twok23 = df[df["year"] == 2024].groupby("month")["AQI"].mean()
#plt.bar(twok23.index, twok23.values)
#plt.show()
avg_per_hour = df.groupby("hour")["AQI"].mean()
#avg_per_hour.plot(kind="bar")

# PM2.5 by hour of the day. This uses the raw hourly readings, because the AQI
# is a 24-hour average and that hides the difference between day and night.
hourly = pd.read_csv("data/station_hourly.csv", parse_dates=["time"])
hourly["hour"] = hourly["time"].dt.hour
pm25_per_hour = hourly.groupby("hour")["ozone"].mean()
pm25_per_hour.plot(kind="bar")
plt.ylabel("Average Ozone (ug/m3)")
plt.show()

#plt.show()

