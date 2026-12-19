import requests
import pandas as pd

# Past weather for R K Puram, hour by hour, in India time.
URL = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude": 28.5648,
    "longitude": 77.1744,
    "hourly": "temperature_2m,relative_humidity_2m,precipitation,surface_pressure,wind_speed_10m,wind_direction_10m,boundary_layer_height",
    "timezone": "Asia/Kolkata",
    "start_date": "2017-01-01",
    "end_date": "2025-12-31",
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

df.to_csv("data/weather.csv", index=False)
print(len(df), "hours of weather saved")
