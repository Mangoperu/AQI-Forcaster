import numpy as np
import pandas as pd
from fastapi import FastAPI
from fastapi.responses import FileResponse
from feature import latest
from predict import predictions

app = FastAPI()

# The last 3 days of real AQI, up to the newest reading. The dashboard draws these.
station = pd.read_csv("data/station_aqi.csv", parse_dates=["time"])
last_time = latest["time"].iloc[0]
past = station[(station["time"] > last_time - pd.Timedelta(hours=72)) & (station["time"] <= last_time)]

# How far off the forecast was on average in 2026, for some hours ahead.
ERROR_HOURS = [0, 1, 3, 6, 12, 18, 24, 36, 48, 72]
ERROR_POINTS = [0, 3, 7, 13, 21, 27, 33, 41, 45, 49]


# The dashboard page.
@app.get("/")
def dashboard():
    return FileResponse("src/aqi/dashboard.html")


@app.get("/forecast")
def forecast():
    aqi_now = int(latest["AQI"].iloc[0])
    result = predictions(latest)

    # We know 4 points: now, 24h, 48h and 72h. np.interp joins them with straight
    # lines, so we get an AQI for every hour in between.
    hours = range(1, 73)
    aqi = np.interp(hours, [0, 24, 48, 72], [aqi_now, result["24h"], result["48h"], result["72h"]])
    error = np.interp(hours, ERROR_HOURS, ERROR_POINTS)

    return {
        "time": str(last_time),
        "aqi_now": aqi_now,
        "forecast": result,
        "hourly": [
            {"hours_ahead": h, "time": str(last_time + pd.Timedelta(hours=h)), "aqi": round(a), "error": round(e)}
            for h, a, e in zip(hours, aqi, error)
        ],
        "past": [
            {"time": str(t), "aqi": None if pd.isna(a) else int(a)}
            for t, a in zip(past["time"], past["AQI"])
        ],
    }
