import json
from pathlib import Path
from datetime import date
from modules.config import DAILY_HISTORY_PATH




def load_history():
    if not DAILY_HISTORY_PATH.exists():
        return []

    with open(DAILY_HISTORY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
    

def save_history(history):
    with open(DAILY_HISTORY_PATH, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)
        


def append_today(stats, crypto_data, stocks_data, year, month):
    history = load_history()
    top_category = None
    
    if stats["Κατηγορία"]:
        top_category = next(iter(stats["Κατηγορία"]))
    
    btc_price = crypto_data.get("bitcoin", {}).get("eur")
    sp500_price = stocks_data.get("S&P500", {}).get("price")
    nasdaq_price = stocks_data.get("NASDAQ", {}).get("price")
    
    entry = {
        'date': str(date.today()),
        'year_month': f"{year}-{month:02d}",
        'monthly_expenses': stats["Συνολικά Έξοδα"], 
        "top_category": top_category,
        "btc": btc_price if btc_price is not None else None,
        "sp500": sp500_price if sp500_price is not None else None,
        "nasdaq": nasdaq_price if nasdaq_price is not None else None,
    }
    
    
    history.append(entry)
    
    save_history(history)