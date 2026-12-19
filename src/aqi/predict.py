import joblib
from feature import test

def predictions(row) :
    model24 = joblib.load("model/target_24h.joblib")
    model48 = joblib.load("model/target_48h.joblib")
    model72 = joblib.load("model/target_72h.joblib")
    model = {"24h": model24, "48h": model48, "72h": model72}
    features = model24.feature_names_in_
    forecast ={} 
    for name, md in model.items():
        pred = md.predict(row[features])
        forecast[name] = int((row["AQI"].iloc[0]+pred[0]).round())
    return forecast


