import pandas as pd
from fastapi import FastAPI
from feature import latest
from predict import predictions

app = FastAPI()

@app.get("/forecast")
def forecast():
    return predictions(latest)
