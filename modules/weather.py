import requests
from modules.config import WEATHER_API_KEY

url = "http://api.openweathermap.org/data/2.5/forecast"


def build_params():
    return {
        "q": "Irakleio",
        "appid": WEATHER_API_KEY,
        "units": "metric",
        "lang": "el",  # Use English to avoid Unicode issues
    }


def get_weather_data():
    params = build_params()
    response = requests.get(url, params=params)
    data = response.json()
    return data

