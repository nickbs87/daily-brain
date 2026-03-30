import requests
import time
from datetime import date
import os
from dotenv import load_dotenv
from modules.sheets import append_transaction_row
from modules.expenses_parser import parse_expense_message
from modules.budget_categories import validate_category, get_valid_categories


load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"



def get_updates(offset=None):
    url = f"{BASE_URL}/getUpdates"
    
    params = {
        "timeout": 30,
        "offset": offset
    }
    r = requests.get(url, params=params)
    return r.json()



def send_message(chat_id, text):
    url = f"{BASE_URL}/sendMessage"
    
    payload = {
        "chat_id": chat_id,
        "text": text
    }
    response = requests.post(url, json=payload)
    return response.json()



def run_bot():
    offset = None
    
    while True:
        updates = get_updates(offset)
        
        for update in updates["result"]:
            offset = update["update_id"] + 1
            
            message = update.get("message")
            
            if not message:
                continue
            
            chat_id = message["chat"]["id"]
            
            if str(chat_id) != str(CHAT_ID):
                continue
            
            text = message.get("text", "")
            
            try:
                amount, category, merchant, note = parse_expense_message(text)
                if not validate_category(category):
                    valid_list = ", ".join(sorted(get_valid_categories()))
                    send_message(chat_id, f"Uknown category: {category}\nValid categories: {valid_list}")
                    continue
                
                today = date.today().isoformat()
                append_transaction_row(today, amount, category, merchant, note)
                reply = (f"Expense recorded: {amount}€ | {category}")
                if merchant:
                    reply += f" | {merchant}"
                if note:
                    reply += f" | {note}"
                
                send_message(chat_id, reply)
                print("Expense recorded")
            except Exception as e:
                print("Error:", e)
                send_message(chat_id, "Could not record expense. Format: ....  .... .... | note")
                
                
            
        time.sleep(2)
            
if __name__ == "__main__":
    run_bot()