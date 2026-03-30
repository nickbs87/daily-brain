from pathlib import Path
from dotenv import load_dotenv
import os



PROJECT_PATH = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_PATH / 'data'
REPORTS_DIR = PROJECT_PATH / "reports"
DAILY_HISTORY_PATH = DATA_DIR / "history.json"
CREDS_PATH = PROJECT_PATH / "credentials" / "brain_creds.json"
TRANSACTIONS_WORKSHEET = "Transactions"
INCOME_WORKSHEET = "Income"
ENV_PATH = PROJECT_PATH / ".env"
load_dotenv(ENV_PATH)

BUDGETS_PATH = DATA_DIR / "budgets.json"
WEEKLY_MENU_DIR = PROJECT_PATH / "weekly_menus"

GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
OPENAI_API_KEY= os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MARKET_CACHE_PATH = DATA_DIR / "market_cache"


TARGET_STOCKS = {    
    "^GSPC":"S&P500",
    "^IXIC":"NASDAQ",
    "VUAA.L":"VUAA",
    "GC=F":"GOLD"
    }



crypto_map = {
    "bitcoin": "BTC",
    "pi-network": "PI",
    "audiera": "AUDIERA"
    }



RECIPE_STYLE = {
    "family_friendly": True,
    "budget_friendly": True,
    "easy_ingredients": True,
    "max_time_minutes": 60,
    "language": "Greek"
}
