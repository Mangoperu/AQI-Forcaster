import requests
import pandas as pd
from datetime import datetime, timedelta
# Past weather for R K Puram, hour by hour, in India time.
URL = "https://archive-api.open-meteo.com/v1/archive"
old = pd.read_csv("data/weather.csv", parse_dates=["time"])
start = old["time"].iloc[-1] - timedelta(days=7)
params = {
    "latitude": 28.5648,
    "longitude": 77.1744,
    "hourly": "temperature_2m,relative_humidity_2m,precipitation,surface_pressure,wind_speed_10m,wind_direction_10m,boundary_layer_height",
    "timezone": "Asia/Kolkata",
    "start_date": start.strftime("%Y-%m-%d"),
    "end_date": datetime.today().date().strftime("%Y-%m-%d"),
}

response = requests.get(URL, params=params, timeout=120)
response.raise_for_status()
data = response.json()

df = pd.DataFrame(data["hourly"])
df["time"] = pd.to_datetime(df["time"])

# Shorter names, easier to type.
df = df.rename(columns={
    "temperature_2m": "temperature",
    "relative_humidity_2m": "humidity",
    "precipitation": "rain",
    "surface_pressure": "pressure",
    "wind_speed_10m": "wind_speed",
    "wind_direction_10m": "wind_direction",
    "boundary_layer_height": "mixing_height",
})
df = pd.concat([old, df]).drop_duplicates(subset="time", keep="last")
df.to_csv("data/weather.csv", index=False)
print(len(df), "hours of weather saved")
