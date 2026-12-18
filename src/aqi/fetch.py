import requests
import pandas as pd
from datetime import datetime, timedelta
URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
yestr_date = datetime.today().date() - timedelta(days=1)
params = {
    "latitude": 28.61,
    "longitude": 77.21,
    "hourly": "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone",
    "timezone": "Asia/Kolkata",
    "start_date": "2022-08-05",
    "end_date": yestr_date.strftime("%Y-%m-%d")
}

response = requests.get(URL, params=params, timeout=120)
response.raise_for_status()
data = response.json()


df = pd.DataFrame(data["hourly"])
df["time"] = pd.to_datetime(df["time"])
df.to_csv("data/data.csv", index = False)


