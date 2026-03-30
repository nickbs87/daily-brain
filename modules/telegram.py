import httpx
import os
from dotenv import load_dotenv
import requests

load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")



def send_telegram_message(text: str):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text
    }
    r = httpx.post(url, json=payload)
    r.raise_for_status()


def send_telegram_document(file_path, caption=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendDocument"
    data = {
        "chat_id": CHAT_ID,
        }
    if caption:
        data["caption"] = caption
    
    with open(file_path, "rb") as f:
        files = {
            "document": f
        }
        response = requests.post(url, data=data, files=files)
        response.raise_for_status()
        return response.json()