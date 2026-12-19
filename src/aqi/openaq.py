import pandas as pd
import os
from dotenv import load_dotenv
import requests
from live import Sensors
from datetime import datetime, timedelta
load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

def get_page(sensor_id, start, page):
    url = f"https://api.openaq.org/v3/sensors/{sensor_id}/hours"
    params = {"datetime_from": start, "limit": 1000, "page": page}
    response = requests.get(url, headers={"X-API-Key": api_key}, params=params, timeout=60)
    response.raise_for_status()
    return response.json()["results"]
final_data = pd.read_csv('data/final_data.csv' , parse_dates=['time'])
start = (final_data["time"].iloc[-1] - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%S+05:30")
new_data = pd.DataFrame(columns=["time"])
for sens , id in Sensors.items():
    page = 1
    df = pd.DataFrame(columns=["time", sens])
    while(True):
        new= pd.json_normalize(get_page(id ,start , page ))
        if(new.empty):
            break
        new = new[['value' , 'period.datetimeFrom.local']]
        new = new.rename(columns={'value':sens , 'period.datetimeFrom.local' : 'time'})
        df = pd.concat([df ,new])
        page += 1
    new_data = new_data.merge(df , how='outer' , on='time')

new_data["time"] = pd.to_datetime(new_data["time"]).dt.tz_localize(None)
new_data["co"] = new_data["co"] / 1000
new_data = new_data.rename(columns={
    "pm25": "pm2_5", "no2": "nitrogen_dioxide", "so2": "sulphur_dioxide",
    "co": "co_mg_m3", "o3": "ozone"})
final_data = pd.concat([final_data, new_data]).drop_duplicates(subset="time", keep="last")
final_data.to_csv('data/final_data.csv', index=False)



        



