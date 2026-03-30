import gspread
from google.oauth2.service_account import Credentials
from pathlib import Path
from modules.config import CREDS_PATH, GOOGLE_SHEET_ID, TRANSACTIONS_WORKSHEET
import pandas as pd
from datetime import datetime
from modules.budget import normalize_transactions





scopes = ["https://www.googleapis.com/auth/spreadsheets"]
creds = Credentials.from_service_account_file(CREDS_PATH, scopes=scopes)
client = gspread.authorize(creds)


def load_transactions_from_sheets(worksheet_name=TRANSACTIONS_WORKSHEET):
    sheet = client.open_by_key(GOOGLE_SHEET_ID)
    worksheet = sheet.worksheet(worksheet_name)
    
    # Get all values instead of records to handle duplicate headers
    values = worksheet.get_all_values()
    if not values:
        return pd.DataFrame()
    
    # Use first row as headers, but clean them
    headers = values[0]
    # Clean headers: remove empty strings and duplicates
    cleaned_headers = []
    seen = set()
    for h in headers:
        h = h.strip()
        if h and h not in seen:
            cleaned_headers.append(h)
            seen.add(h)
        elif h and h in seen:
            # If duplicate, add a number suffix
            counter = 1
            new_h = f"{h}_{counter}"
            while new_h in seen:
                counter += 1
                new_h = f"{h}_{counter}"
            cleaned_headers.append(new_h)
            seen.add(new_h)
        else:
            # Empty header, skip
            continue
    
    # Create DataFrame with cleaned headers
    data = values[1:]  # Skip header row
    if len(data) == 0:
        return pd.DataFrame(columns=cleaned_headers)
    
    # Ensure all rows have the same number of columns as headers
    max_cols = len(cleaned_headers)
    cleaned_data = []
    for row in data:
        # Pad or truncate row to match headers
        if len(row) < max_cols:
            row.extend([''] * (max_cols - len(row)))
        elif len(row) > max_cols:
            row = row[:max_cols]
        cleaned_data.append(row)
    
    df = pd.DataFrame(cleaned_data, columns=cleaned_headers)
    
    # Filter out completely empty rows
    df = df.dropna(how='all')
    
    # Filter out rows where date is empty or invalid
    if 'date' in df.columns:
        df = df[df['date'].notna() & (df['date'] != '')]
    
    return normalize_transactions(df)


def append_transaction_row(date, amount, category, merchant="", note=""):
    sheet = client.open_by_key(GOOGLE_SHEET_ID)
    worksheet = sheet.worksheet(TRANSACTIONS_WORKSHEET)
    row = [date, amount, category, merchant, note]
    worksheet.append_row(row, value_input_option="USER_ENTERED")
    
    
    
