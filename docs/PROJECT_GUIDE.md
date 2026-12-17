# AQI Forecaster: Project Guide

This is my notebook for the project. It explains what I am building, the facts the code depends on, the choices I made and why, and the new words I learned. I add to it after every work session.

## 1. What is this project?

### The goal in one line

Predict the **Air Quality Index (AQI)** for Indian cities **1 to 3 days ahead** (24 to 72 hours).

### What it will do when finished

- Download fresh air-pollution data by itself every day.
- Retrain its model with the new data.
- Show the predictions on a website (dashboard) and through an API (a way for other programs to ask for the numbers).

### The big picture

Data flows from left to right. Each box needs the box before it, so I build them **in this order**. Colours show where I am.

[[diagram:pipeline]]

### Rules I set for myself

- **Start with one city: Delhi.** Adding more cities later should only mean adding their coordinates to a list.
- **Use India's AQI (from CPCB), not the US AQI.** People in India know the Indian scale.
- **Predict the pollutants, then turn them into AQI.** One model gives both, and I can see exactly how the AQI is worked out.
- **My model must beat a simple guess.** If it can't, it isn't useful (see section 6).

## 2. Files in the project

| File | What it does |
|---|---|
| src/aqi/fetch.py | Downloads hourly pollution data and saves it to data.csv |
| src/aqi/aqi.py | Will turn the raw data into Indian AQI (just started) |
| data.csv | The downloaded data. Not saved in git, because it is big and can be downloaded again |
| docs/PROJECT_GUIDE.md | The text of this guide |
| docs/build_pdf.py | Turns the guide into this PDF |
| pyproject.toml, uv.lock | Project settings and the exact library versions |
| .gitignore | A list of files git should not save |

**Rule: one file, one job.** fetch.py only downloads. aqi.py only calculates. If the maths has a bug, I can fix it without touching the download code.

## 3. Where the data comes from

I use the free **Open-Meteo Air Quality API**. No account or key is needed.

- Web address: https://air-quality-api.open-meteo.com/v1/air-quality
- Docs: https://open-meteo.com/en/docs/air-quality-api (look for "Hourly Parameter Definition")
- The numbers come from **CAMS**, a big European computer model of the air. So they are estimates from a model, not readings from a sensor on a street.

### What I ask the API for

| Setting | Value | Why |
|---|---|---|
| latitude, longitude | 28.61, 77.21 | Delhi |
| hourly | pm10, pm2_5, carbon_monoxide, nitrogen_dioxide, sulphur_dioxide, ozone | The 6 pollutants India's AQI uses that the API has for Delhi |
| timezone | Asia/Kolkata | Times in Indian time, not UTC |
| start_date | 2022-08-05 | The first day with real data for Delhi |
| end_date | yesterday | Today's later hours haven't happened yet, so they are only guesses |

**Date format matters.** The API only accepts `YYYY-MM-DD`, like `2026-12-12`. Even the dashes matter: `12/12/2026` gives the error *"Invalid date format"*.

### Which pollutants I can get

India's AQI can use 8 pollutants. The API has 6 of them for Delhi:

| Pollutant | Name in the API | Do I have it? |
|---|---|---|
| PM10 | pm10 | Yes |
| PM2.5 | pm2_5 | Yes |
| NO2 (nitrogen dioxide) | nitrogen_dioxide | Yes |
| SO2 (sulphur dioxide) | sulphur_dioxide | Yes |
| CO (carbon monoxide) | carbon_monoxide | Yes |
| O3 (ozone) | ozone | Yes |
| NH3 (ammonia) | ammonia | No, only for Europe |
| Pb (lead) | none | No, not offered |

**Is 6 enough?** Yes. India's rule says you need at least 3 pollutants, and one of them must be PM2.5 or PM10.

I skipped CO2 and methane (they matter for climate, not AQI), UV index and pollen. **Dust** might be added later to help the model with dust-storm days.

### Units: the CO trap

| Pollutant | Unit from the API | Unit India's AQI uses | What to do |
|---|---|---|---|
| PM10, PM2.5, NO2, SO2, O3 | µg/m³ | µg/m³ | Nothing |
| CO | µg/m³ | **mg/m³** | Divide by 1000 |

µg/m³ means micrograms in one cubic metre of air. 1 mg = 1000 µg. I check units myself with `data["hourly_units"]`.

### How much history there is

When I asked for data from 2013, I got 122,256 rows, but only 38,203 had numbers in them. The rest were empty. **Real data for Delhi starts on 5 August 2022.**

[[diagram:timeline]]

**Why winters matter:** Delhi's air is worst from October to January. I have only **4 full winters**, so the model sees that pattern just 4 times. That's not much, and one strange winter could confuse it. So I'll start with simple models.

**Why winter air is worse:**

- **Temperature inversion:** cold air sits near the ground under warmer air, like a lid on a pot. The pollution can't rise and spread out.
- **Little wind:** nothing blows the pollution away.
- **Stubble burning:** farmers in Punjab and Haryana burn crop waste in October and November, and the smoke drifts to Delhi.
- **Diwali fireworks** and more fires for heating.

## 4. How India's AQI is worked out

The rules come from CPCB (Central Pollution Control Board), in its 2014 National AQI document. **I must check these numbers against the official CPCB PDF before using them in code.**

### The AQI scale

AQI is a score from 0 to 500. Higher means dirtier air.

[[diagram:scale]]

### The whole calculation in 4 steps

[[diagram:aqi_steps]]

### Step 1: Average the hourly numbers

India's AQI doesn't use single hours. It uses averages:

- **24-hour average** for PM10, PM2.5, NO2 and SO2.
- **8-hour average** for CO and O3.

A 24-hour average only counts if at least **16 of the 24 hours** have data.

### Step 2: Find the band

Each pollutant has a table of **bands** (ranges). Find which band the averaged number falls in.

| Pollutant (unit, average) | Good | Satisfactory | Moderate | Poor | Very Poor | Severe |
|---|---|---|---|---|---|---|
| PM10 (µg/m³, 24 h) | 0–50 | 51–100 | 101–250 | 251–350 | 351–430 | 430+ |
| PM2.5 (µg/m³, 24 h) | 0–30 | 31–60 | 61–90 | 91–120 | 121–250 | 250+ |
| NO2 (µg/m³, 24 h) | 0–40 | 41–80 | 81–180 | 181–280 | 281–400 | 400+ |
| SO2 (µg/m³, 24 h) | 0–40 | 41–80 | 81–380 | 381–800 | 801–1600 | 1600+ |
| O3 (µg/m³, 8 h) | 0–50 | 51–100 | 101–168 | 169–208 | 209–748 | 748+ |
| CO (mg/m³, 8 h) | 0–1.0 | 1.1–2.0 | 2.1–10 | 10.1–17 | 17.1–34 | 34+ |

### Step 3: Turn it into a sub-index

A **sub-index** is one pollutant's own AQI score. Inside a band, the score goes up in a straight line. So the formula just finds how far along the band the number is:

```
Sub-index = (I_hi - I_lo) / (BP_hi - BP_lo) * (C - BP_lo) + I_lo
```

- **C:** the averaged number
- **BP_lo, BP_hi:** the bottom and top of the band's pollution range
- **I_lo, I_hi:** the bottom and top of the band's AQI range

**Example: PM2.5 = 85 µg/m³.** 85 is in the Moderate band: pollution 61–90, AQI 101–200.

[[diagram:subindex]]

(200 - 101) / (90 - 61) × (85 - 61) + 101 = 3.414 × 24 + 101 = about **183**, which is **Moderate**.

### Step 4: Take the biggest

- **Final AQI = the biggest sub-index.** Not the average. The worst pollutant decides.
- That pollutant is called the **prominent pollutant**.

### Questions my code must answer

- **Gaps between bands:** PM2.5 = 60.5 is above 60 but below 61, so it fits no band. What should the code do?
- **The top band has no ceiling:** "250+" has no top number, so the formula can't run. What happens at 300?
- **The first rows:** the first hours of the data don't have 24 hours before them to average.

## 5. Plan for aqi.py

| Step | What to do | How I'll check it |
|---|---|---|
| 1. Load | Read data.csv, using `parse_dates` so `time` stays a date | `.info()` shows time as datetime64 |
| 2. Convert CO | Make a new column `co_mg_m3`, keep the original | Values are a few mg/m³, not thousands |
| 3. Average | 24-hour or 8-hour averages with `.rolling()`; use `min_periods` for the 16-hour rule | First rows are empty, later rows are smooth |
| 4. Sub-index | One function for all 6 pollutants, each with its own table | PM2.5 = 85 gives about 183 |
| 5. Final AQI | Biggest sub-index per row, plus the prominent pollutant's name | Spot-check a few rows by hand |

**Tip:** my hand calculations become my tests. If the code disagrees with the paper, the code is wrong.

## 6. Choices I made and why

| Choice | Why |
|---|---|
| Delhi first | Get one city fully working before adding more |
| Indian AQI, not US AQI | Different scales; people in India know the CPCB one |
| Predict pollutants, then work out AQI | One model, both answers, and the AQI maths stays clear |
| Keep raw data untouched | Change it in a later step, so a mistake can be fixed without downloading again |
| Put the unit in the column name (co_mg_m3) | Months later, the name still tells me the unit |
| data.csv not in git | It is big, changes often, and can be downloaded again |
| end_date = yesterday | History should contain only things that really happened |
| Test on the newest data | Shuffling would let the model "peek" at the future and look better than it is |
| Compare with simple guesses | The model must beat Open-Meteo's own forecast and "tomorrow = today" |
| Automation later | A scheduler only repeats the script, so the script must be right first |

### Training and testing: split by time

To test the model fairly, I hide the newest data from it during training, then check its predictions on that hidden part. I never shuffle hours randomly, because then the model would train on hours that come after the ones it is tested on.

[[diagram:split]]

## 7. Word list

### Python and pandas

- **DataFrame:** pandas' table, with rows and named columns.
- **Index:** the row numbers pandas adds by itself (0, 1, 2…). They don't come from the API.
- **Slicing:** taking part of a list or table, e.g. `items[:24]` for the first 24.
- **head(n):** gives the first n rows. If I give no number, it gives 5.
- **Default argument:** the value a function uses when I pass nothing. Hover over the function in VS Code or run `help()` to see it.
- **NaN:** "not a number". It's how pandas marks an empty cell.
- **df.info():** shows the row count, how many cells have data, and each column's type. It prints by itself and gives back nothing, so `print(df.info())` shows an extra `None`.
- **dtype:** a column's type, e.g. float64 (decimal numbers), datetime64 (dates), object (text).
- **first_valid_index():** where the first non-empty value in a column is.
- **datetime / timedelta:** a moment in time / a length of time. `date - timedelta(days=1)` is the day before.
- **strftime / isoformat:** turn a date into text. `%Y-%m-%d` and `.isoformat()` both give `2026-12-12`.
- **Relative path:** a file name like "data.csv". Python looks for it in the folder I run the script from, not the script's folder.
- **CSV vs Parquet:** CSV is plain text and forgets types, so dates come back as text. Parquet remembers types and is smaller.
- **rolling():** works out a value over a moving window of rows, like a 24-hour average. `min_periods` says how many filled values the window needs.
- **snake_case:** Python's naming style: lowercase with underscores, like `co_mg_m3`.

### Git

[[diagram:git]]

- **Commit:** a saved snapshot of the project with a short message saying what changed. Only commit code I've just seen work.
- **Remote / origin:** a nickname for the GitHub address of the project. `origin` is the usual name.
- **Push:** send my commits to GitHub. The first time: `git push -u origin main`. After that: `git push`.
- **.gitignore:** the list of files git should not save.
- **LF / CRLF warning:** Windows and Linux end lines differently. The warning is harmless.

### Air quality

- **PM2.5 / PM10:** tiny particles in the air, at most 2.5 or 10 micrometres wide. PM2.5 is about 30 times thinner than a hair and gets deep into the lungs.
- **µg/m³ / mg/m³:** micrograms / milligrams in one cubic metre of air. 1 mg = 1000 µg.
- **AQI:** a 0–500 score made from pollution levels, so anyone can understand the risk without knowing units.
- **Sub-index:** one pollutant's own AQI score.
- **Prominent pollutant:** the pollutant with the highest sub-index. It sets the AQI.
- **US AQI vs Indian AQI:** different bands and names, so the same air gets different numbers.
- **CAMS:** the European air-quality computer model behind Open-Meteo's data.

### Machine learning

- **Target:** the thing the model predicts.
- **Feature:** an input the model uses, like hour of day or wind speed.
- **Baseline:** a simple guess the model has to beat to be useful.
- **Data leakage:** future information sneaking into training data, so the model looks better than it really is.

### Pipelines and automation

- **Data pipeline:** the steps that download, clean and store data.
- **Incremental fetch:** downloading only the new data instead of everything again.
- **Idempotent:** running a job twice gives the same result as running it once (for example, no repeated rows).
- **Scheduler:** something that starts a script at set times, like Windows Task Scheduler, GitHub Actions or cron.

## 8. Mistakes I learned from

| What happened | What I learned |
|---|---|
| `head()` showed 5 rows, not 24 | Functions have default values; check them |
| `len(df)` said 122,256 rows | Counting rows isn't counting data; check for empty cells |
| US AQI hardly moved while PM2.5 fell 17% | AQI uses 24-hour averages, so it changes slowly |
| I ticked every box on the docs page | More columns isn't better; each one needs a reason |
| `print(df.info())` printed `None` | Some functions print and give back nothing |
| end_date = today pulled in future hours | Don't let future data slip into history |
| `%d/%m/%Y` crashed the download | The API decides the date format, dashes included |
| My fix "didn't work" | Save the file (Ctrl+S) before running it |
| A comment described code I had deleted | A wrong comment is worse than no comment |
| The docs weren't clear | Try the API directly and see what happens |

## 9. To do

- Build aqi.py, steps 1 to 5 (section 5).
- Paper exercise: work out the sub-index for PM10 = 180 µg/m³. If PM2.5's sub-index is 183 at the same time, what's the final AQI, and which pollutant is prominent?
- Save data in a `data/` folder, using `pathlib.Path(__file__)` to build the path, and ignore the whole folder in git.
- Add pandas to the project's libraries with `uv add pandas` (pyproject.toml only lists requests right now).
- Later, for automation: download only new data (overlap a few days, then `drop_duplicates`); run it on a schedule (GitHub Actions is a good fit); work out "yesterday" in Indian time, because servers use UTC.
- Optional: set up an SSH key so pushing to GitHub doesn't need a browser login.
- Add weather data (wind, temperature, humidity, rain) as model inputs.

## 10. Change log

| Date | Commit | What changed |
|---|---|---|
| 2026-12-13 | a023040 | First setup, with a script that downloads AQI data |
| 2026-12-13 | 2de9e08 | Download all pollutant history for Delhi and save it to CSV |
| 2026-12-13 | 6112154 | Download data only up to yesterday, so no forecast hours |
| 2026-12-17 | not yet | Added this project guide |
