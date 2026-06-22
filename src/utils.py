import pandas as pd
import numpy as np
from statsmodels.tsa.stattools import adfuller
import time
import requests


def get_openmeteo_historical(
    latitude,
    longitude,
    list_of_vars,
    start_date="2022-01-01",
    end_date="2025-12-31",
    type="weather"
):
    if type == "weather":
        url = "https://archive-api.open-meteo.com/v1/archive"
        key_period = "daily"
    else: # air-quality
        url = "https://air-quality-api.open-meteo.com/v1/air-quality"
        key_period = "hourly"


    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        key_period: list_of_vars,
        "timezone": "America/Mexico_City"
    }
        
    response = requests.get(url, params=params, timeout=1000)
    data = response.json()
    
    while "error" in data.keys():
        print(data["reason"])
        if "Minutely API request limit exceeded" in data["reason"]:
            time.sleep(60)
            response = requests.get(url, params=params, timeout=1000)
            data = response.json()
        
    # Convert to DataFrame
    frame_data = {'date': pd.to_datetime(data[key_period]['time'])}
    frame_data.update({var: data[key_period][var] for var in list_of_vars})
    df_weather = pd.DataFrame(frame_data)
    
    return df_weather.set_index('date')


def summarize_time_series(data):
    data = data.dropna()
    stats = {
        "Count": data.shape[0],
        "Mean": np.mean(data),
        "Std Dev": np.std(data),
        "Skewness": data.skew(),
        "Kurtosis": data.kurt(),
        # Measure of relative variability
        "Coeff of Variation": np.std(data) / np.mean(data),
        # First-order autocorrelation
        "Autocorr (Lag 1)": data.autocorr(lag=1),
        "Autocorr (Lag 2)": data.autocorr(lag=2),
        "Autocorr (Lag 3)": data.autocorr(lag=3),
        "Autocorr (Lag 4)": data.autocorr(lag=4),
        "Autocorr (Lag 5)": data.autocorr(lag=5),
        "Autocorr (Lag 6)": data.autocorr(lag=6),
        "Autocorr (Lag 7)": data.autocorr(lag=7),
        "Autocorr (Lag 28)": data.autocorr(lag=28),
        "ADF p-value": adfuller(data)[1]
    }
    
    return pd.Series(stats)