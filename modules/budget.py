import json
import pandas as pd


def normalize_transactions(df):
    df = df.copy()

    required_columns = {"date", "amount", "category", "merchant", "note"}
    current_columns = set(df.columns)
    missing_columns = required_columns - current_columns

    if missing_columns:
        raise ValueError(f"Λείπουν στήλες από το Excel/Sheet: {sorted(missing_columns)}")

    # Date cleanup
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    if df["date"].isna().any():
        bad_rows = df[df["date"].isna()]
        raise ValueError(f"Υπάρχουν γραμμές με άκυρη ημερομηνία:\n{bad_rows}")

    # Amount cleanup
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    if df["amount"].isna().any():
        bad_rows = df[df["amount"].isna()]
        raise ValueError(f"Υπάρχουν γραμμές με άκυρο amount:\n{bad_rows}")

    # Text cleanup
    for col in ["category", "merchant", "note"]:
        df[col] = df[col].fillna("").astype(str).str.strip()

    return df


def parse_year_month(s: str) -> tuple[int, int]:
    try:
        year_str, month_str = s.split("-")
        year = int(year_str)
        month = int(month_str)

        if not (1 <= month <= 12):
            raise ValueError("Month out of range")

        return year, month

    except Exception:
        raise ValueError("Χρήση: --month YYYY-MM (π.χ. 2026-02)")


def filter_period(df, year=None, month=None, from_date=None, to_date=None):
    df = df.copy()
    dt = pd.to_datetime(df["date"])

    if from_date is not None and to_date is not None:
        if from_date > to_date:
            raise ValueError("from_date cannot be later than to_date")

        return df[(dt.dt.date >= from_date) & (dt.dt.date <= to_date)]

    if year is not None and month is not None:
        return df[(dt.dt.year == year) & (dt.dt.month == month)]

    return df


def expenses_analyzer(df_period):
    monthly_total = float(df_period["amount"].sum())

    by_category = (
        df_period.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
        .to_dict()
    )

    last_5_df = df_period.sort_values("date", ascending=False).head(5).copy()
    last_5_df["date"] = last_5_df["date"].dt.strftime("%Y-%m-%d")
    last_5 = last_5_df.to_dict("records")

    stats = {
        "Κατηγορία": by_category,
        "Τελευταίες Συναλλαγές": last_5,
        "Συνολικά Έξοδα": monthly_total,
    }

    return stats


def load_budgets(path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def compare_with_budget(by_category: dict, budgets: dict) -> dict:
    results = {}

    all_categories = set(by_category) | set(budgets)

    for category in all_categories:
        actual = by_category.get(category, 0)
        budget = budgets.get(category)

        if budget is None:
            status = "NO_BUDGET"
        elif actual > budget:
            status = "OVER"
        else:
            status = "OK"

        results[category] = {
            "actual": actual,
            "budget": budget,
            "difference": None if budget is None else actual - budget,
            "status": status,
        }

    return results