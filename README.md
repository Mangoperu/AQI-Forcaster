# Delhi AQI forecaster

Forecasts the air quality index (AQI) at R K Puram, Delhi, for the next three days.

Live site: https://aqi-forcaster.onrender.com (it runs on a free server, so the first load can take about a minute)

![The dashboard](images/dashboard.png)

Delhi's AQI often stays above 300 for days in winter. I wanted to see how well the next few days could be predicted from one station's readings and the weather, and then have it run by itself.

## Results

I trained on 2017 to 2025 and tested on 2026. The numbers are the average error in AQI points. The baseline is simply guessing that the AQI will stay the same.

| Forecast | Baseline | Random forest | LightGBM (used) |
|---|---|---|---|
| 24 hours | 39.5 | 34.3 | 32.8 |
| 48 hours | 53.3 | 45.7 | 44.4 |
| 72 hours | 59.5 | 49.2 | 48.0 |

So the final model is 17 to 19% better than the baseline. I chose the settings by training on past years and checking on 2023, 2024 and 2025 in turn. 2026 was not used for that.

After testing, I retrained the models on all the data, including 2026. Those are the ones running on the site.

## How it works

1. `openaq.py` and `weather.py` download new pollution readings and weather.
2. `aqi.py` turns the pollutants into AQI using the CPCB rules (24-hour averages, or 8-hour for CO and ozone).
3. `feature.py` joins everything and adds the AQI from one day and one week ago.
4. `model.py` trains three LightGBM models, for 24, 48 and 72 hours ahead. They predict the change in AQI, not the AQI itself.
5. `api.py` serves the forecast and the dashboard with FastAPI.

GitHub Actions gets new data three times a day and retrains the models every Sunday. Each update is committed here, and Render then redeploys the site.

The dashboard shows every hour up to 72. The hours between the three forecasts are filled in with straight lines. I also tried running the 24-hour model on older rows to reach those hours, but that was less accurate.

## Run it yourself

You need [uv](https://docs.astral.sh/uv/).

```
git clone https://github.com/Mangoperu/AQI-Forcaster.git
cd AQI-Forcaster
uv sync
uv run src/aqi/aqi.py
uv run fastapi dev src/aqi/api.py
```

Then open http://127.0.0.1:8000. The forecast as JSON is at `/forecast`.

To download new data, get a free [OpenAQ](https://openaq.org) key and put it in a file called `.env`:

```
OPENAQ_API_KEY=your_key
```

Then run `openaq.py`, `weather.py` and `aqi.py`, in that order. To retrain, run `model.py`.

## Limits

- It covers one station, not the whole city.
- The station has gaps. About 12% of the hours in 2026 are missing.
- It only uses weather up to the latest reading, not the weather forecast, so it can miss sudden changes such as rain or strong wind.

## Data

- AQI for 2017 to 2023 and pollutants for 2024 and 2025: [OpenCity](https://data.opencity.in/dataset/delhi-hourly-air-quality-reports), from CPCB
- Pollutants from 2026: [OpenAQ](https://openaq.org)
- Weather: [Open-Meteo](https://open-meteo.com)
