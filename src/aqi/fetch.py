import requests
URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

params = {
    "latitude": 28.61,
    "longitude": 77.21,
    "hourly": "pm2_5,us_aqi",
    "past_days": 1,
    "forecast_days": 0,
    "timezone": "Asia/Kolkata",
}

response = requests.get(URL, params=params, timeout=10)
response.raise_for_status()
data = response.json()
#print(data)
#print(data["hourly"]["us_aqi"])
#print(len(data["hourly"]["us_aqi"]))

import pandas as pd
df = pd.DataFrame(data["hourly"])
df["time"] = pd.to_datetime(df["time"])
print(df.head(24))

