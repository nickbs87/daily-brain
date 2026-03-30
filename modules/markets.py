import yfinance as yf
import pandas as pd
import requests_cache
import requests
from dotenv import load_dotenv
import os
from modules.config import MARKET_CACHE_PATH, TARGET_STOCKS
from tenacity import retry, stop_after_attempt, wait_fixed



load_dotenv()
api_key = os.getenv("COINGECKO_API_KEY")


BASE_URL = "https://api.coingecko.com/api/v3/simple/price"




def build_headers():
    return {
        "x-cg-demo-api-key": api_key
        }
    
def build_params():
    return {
        "vs_currencies":"eur",
        "ids":"bitcoin,pi-network,audiera",
        "include_24hr_change": "true",
        }
 
requests_cache.install_cache(str(MARKET_CACHE_PATH), expire_after=600)

@retry(stop = stop_after_attempt(5), wait= wait_fixed(3))   
def fetch_json(url, headers=None, params=None):
    r = requests.get(url, headers=headers, params=params, timeout=10)
    r.raise_for_status()
    return r.json()


def get_crypto_data():
    headers = build_headers()
    params = build_params()
    return fetch_json(BASE_URL, headers=headers, params=params)
    
   

def get_stocks_data():
    tickers = list(TARGET_STOCKS.keys())
    df = yf.download(tickers=tickers,
                     period="5d",
                     interval="1d",
                     auto_adjust=False,
                     progress=False,
                     group_by="ticker"
                     )
    stocks_data = {}
    for ticker, display_name in TARGET_STOCKS.items():
        try:
            close_series = df[ticker]["Close"].dropna()
            if close_series.empty:
                continue
            last_close = float(close_series.iloc[-1])
            if len(close_series) < 2:
                continue
            
            previous_close = float(close_series.iloc[-2])
            price = last_close
            
            change_pct = ((last_close - previous_close) / previous_close) * 100
            stocks_data[display_name] = {"price":price, "change_pct": change_pct}
        except Exception:
            continue             

    return stocks_data    


