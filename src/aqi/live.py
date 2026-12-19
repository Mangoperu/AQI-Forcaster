import os
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")
if api_key is None:
    print("please enter your api key in .env file")
    raise SystemExit
else:
    print("key found!")

import requests 
url = "https://api.openaq.org/v3/locations/17/sensors" 
response = requests.get(url, headers={"X-API-Key": api_key}) 
print(response.status_code) 

# for sensor in response.json()["results"]:
#     print(sensor["id"], sensor["parameter"]["name"], sensor["parameter"]["units"])

Sensors = { "pm25": 12234787, "pm10": 12234786, "no2": 12234784, "so2": 12234789, "co": 12234782, "o3": 12234785, }
