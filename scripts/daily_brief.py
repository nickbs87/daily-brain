from pathlib import Path
import argparse
from datetime import datetime, date
from concurrent.futures import ThreadPoolExecutor
import logging

from modules.budget import (
    parse_year_month,
    filter_period,
    expenses_analyzer,
    load_budgets,
    compare_with_budget,
)
from modules.income import (
    income_analyzer,
    load_income_from_sheets,
)
from modules.telegram import (
    send_telegram_message,
    send_telegram_document,
)
from modules.sheets import load_transactions_from_sheets
from modules.markets import get_crypto_data, get_stocks_data
from modules.weather import get_weather_data
from modules.report import build_report, save_md
from modules.weekly_menu import (
    get_weekly_menu_plan,
    save_weekly_menu_md,
    save_weekly_menu_pdf,
)
from modules.config import BUDGETS_PATH
from modules.logging_config import setup_logging
from modules.history import append_today

logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Daily Brain Report")

    parser.add_argument(
        "--month",
        type=str,
        help="Month in YYYY-MM format. Example: 2026-03",
    )
    parser.add_argument(
        "--from",
        dest="from_",
        type=str,
        help="Start date in YYYY-MM-DD format. Example: 2026-03-24",
    )
    parser.add_argument(
        "--to",
        type=str,
        help="End date in YYYY-MM-DD format. Example: 2026-04-26",
    )
    parser.add_argument(
        "--budgets",
        type=Path,
        default=BUDGETS_PATH,
        help="Path to budgets file",
    )
    parser.add_argument(
        "--no-telegram",
        action="store_true",
        help="Do not send Telegram message",
    )
    parser.add_argument(
        "--no-markets",
        action="store_true",
        help="Skip markets data",
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Do not save markdown report",
    )

    args = parser.parse_args()

    setup_logging()
    logger.info("Daily Brain started")

    # -----------------------------
    # Resolve mode
    # -----------------------------
    mode = "current"
    now = datetime.now()
    year, month = now.year, now.month
    is_current = True
    from_date = None
    to_date = None

    # Validation: from/to must come together
    if (args.from_ and not args.to) or (args.to and not args.from_):
        logger.error("Πρέπει να δώσεις και --from και --to μαζί.")
        raise ValueError("Both --from and --to are required together.")

    if args.from_ and args.to:
        mode = "range"
        try:
            from_date = datetime.strptime(args.from_, "%Y-%m-%d").date()
            to_date = datetime.strptime(args.to, "%Y-%m-%d").date()
        except ValueError:
            logger.error("Οι ημερομηνίες πρέπει να είναι της μορφής YYYY-MM-DD.")
            raise

        if from_date > to_date:
            logger.error("Το --from δεν μπορεί να είναι μετά το --to.")
            raise ValueError("from_date cannot be later than to_date")

        year = None
        month = None
        is_current = False

    elif args.month:
        mode = "month"
        year, month = parse_year_month(args.month)
        is_current = (year == now.year and month == now.month)

    logger.info(
        f"Mode resolved: mode={mode}, year={year}, month={month}, "
        f"from_date={from_date}, to_date={to_date}, is_current={is_current}"
    )

    # -----------------------------
    # Load transactions
    # -----------------------------
    try:
        df = load_transactions_from_sheets()
        logger.info("Transactions loaded from Google Sheets")
    except Exception as e:
        logger.error(f"Failed to load transactions from Google Sheets: {e}")
        raise

    try:
        df_income = load_income_from_sheets()
        logger.info("Income loaded from Google Sheets")
    except Exception as e:
        logger.error(f"Failed to load income from Google Sheets: {e}")
        raise

    # -----------------------------
    # Filter selected period
    # -----------------------------
    df_period = filter_period(
        df,
        year=year,
        month=month,
        from_date=from_date,
        to_date=to_date,
    )

    df_income_period = filter_period(
        df_income,
        year=year,
        month=month,
        from_date=from_date,
        to_date=to_date,
    )

    logger.info("Period filtering completed")

    # -----------------------------
    # Analyze expenses / income
    # -----------------------------
    stats = expenses_analyzer(df_period)
    logger.info("Expense stats calculated")

    income_stats = income_analyzer(df_income_period)
    logger.info("Income stats calculated")

    by_category = stats["Κατηγορία"]

    budgets = load_budgets(args.budgets)
    budget_status = compare_with_budget(by_category, budgets)
    logger.info("Budgets loaded and compared")

    # -----------------------------
    # Markets
    # -----------------------------
    crypto_data = {}
    stocks_data = {}

    if not args.no_markets and is_current:
        with ThreadPoolExecutor(max_workers=2) as executor:
            crypto_future = executor.submit(get_crypto_data)
            stocks_future = executor.submit(get_stocks_data)

            try:
                crypto_data = crypto_future.result()
                logger.info("Crypto data fetched")
            except Exception as e:
                crypto_data = {}
                logger.warning(f"Failed to fetch crypto data: {e}")

            try:
                stocks_data = stocks_future.result()
                logger.info("Stocks data fetched")
            except Exception as e:
                stocks_data = {}
                logger.warning(f"Failed to fetch stocks data: {e}")
    else:
        logger.info("Markets skipped (--no-markets or not current month)")

    # -----------------------------
    # Weather
    # -----------------------------
    if is_current:
        try:
            weather_data = get_weather_data()
            logger.info("Weather data collected")
        except Exception as e:
            weather_data = {}
            logger.warning(f"Failed to fetch weather data: {e}")
    else:
        weather_data = {}
        logger.info("Weather skipped (not current month)")

    # -----------------------------
    # Weekly menu (Sunday only)
    # -----------------------------
    menu_path = None

    if date.today().weekday() == 6:
        try:
            menu_text = get_weekly_menu_plan()
            md_path = save_weekly_menu_md(menu_text)
            menu_path = save_weekly_menu_pdf(md_path)
            logger.info("Weekly menu created")
        except Exception as e:
            logger.warning(f"Failed to create weekly menu: {e}")

    # -----------------------------
    # Build report
    # -----------------------------
    report_text = build_report(
        stats=stats,
        income_stats=income_stats,
        budget_status=budget_status,
        crypto_data=crypto_data,
        stocks_data=stocks_data,
        weather_data=weather_data,
        year=year,
        month=month,
        is_current=is_current,
        mode=mode,
        from_date=from_date,
        to_date=to_date,
    )
    logger.info("Report built")

    # -----------------------------
    # Save markdown
    # -----------------------------
    if not args.no_save:
        try:
            save_md(report_text)
            logger.info("Markdown report saved")
        except Exception as e:
            logger.error(f"Failed to save markdown report: {e}")
    else:
        logger.info("Markdown saving skipped (--no-save)")

    # -----------------------------
    # Save history only for current/month mode
    # -----------------------------
    if mode != "range":
        try:
            append_today(stats, crypto_data, stocks_data, year, month)
            logger.info("Daily data saved to history")
        except Exception as e:
            logger.warning(f"Failed to append history: {e}")
    else:
        logger.info("History append skipped (custom range mode)")

    # -----------------------------
    # Telegram
    # -----------------------------
    if not args.no_telegram:
        try:
            send_telegram_message(report_text)
            logger.info("Telegram message sent")

            if menu_path is not None:
                send_telegram_document(
                    menu_path,
                    caption="🍲 Weekly menu PDF ready",
                )
                logger.info("Weekly menu PDF sent")

        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")
    else:
        logger.info("Telegram sending skipped (--no-telegram)")

    logger.info("Daily Brain finished")


if __name__ == "__main__":
    main()