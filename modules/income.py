import gspread
import pandas as pd
from google.oauth2.service_account import Credentials

from modules.config import CREDS_PATH, GOOGLE_SHEET_ID, INCOME_WORKSHEET


scopes = ["https://www.googleapis.com/auth/spreadsheets"]
creds = Credentials.from_service_account_file(CREDS_PATH, scopes=scopes)
client = gspread.authorize(creds)


def load_income_from_sheets(worksheet_name=INCOME_WORKSHEET):
    sheet = client.open_by_key(GOOGLE_SHEET_ID)
    worksheet = sheet.worksheet(worksheet_name)
    records = worksheet.get_all_records()

    df = pd.DataFrame(records)

    if df.empty:
        raise ValueError("Το Income sheet είναι κενό.")

    required_columns = {"date", "source", "amount", "note"}
    current_columns = set(df.columns)
    missing_columns = required_columns - current_columns

    if missing_columns:
        raise ValueError(f"Λείπουν στήλες από το Income sheet: {sorted(missing_columns)}")

    # Καθάρισμα date
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    if df["date"].isna().any():
        bad_rows = df[df["date"].isna()]
        raise ValueError(f"Υπάρχουν γραμμές με άκυρη ημερομηνία:\n{bad_rows}")

    # Καθάρισμα amount
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    if df["amount"].isna().any():
        bad_rows = df[df["amount"].isna()]
        raise ValueError(f"Υπάρχουν γραμμές με άκυρο ποσό:\n{bad_rows}")

    # Καθάρισμα κειμένων
    for col in ["source", "note"]:
        df[col] = df[col].fillna("").astype(str).str.strip()

    return df


def income_analyzer(df_period):
    monthly_total_income = float(df_period["amount"].sum())

    by_source = (
        df_period.groupby("source")["amount"]
        .sum()
        .sort_values(ascending=False)
        .to_dict()
    )

    stats = {
        "Πηγή": by_source,
        "Συνολικά Έσοδα": monthly_total_income,
    }

    return stats


# def append_income_row(date, source, amount, note=""):
#     sheet = client.open_by_key(GOOGLE_SHEET_ID)
#     worksheet = sheet.worksheet(INCOME_WORKSHEET)
#     row = [date, source, amount, note]
#     worksheet.append_row(row, value_input_option="USER_ENTERED")


