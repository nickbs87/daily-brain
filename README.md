# Daily Brain

Personal automation system that generates a daily financial
and information brief.

## Features

-Expense analysis from Google Sheets
-Income tracking
-Budget monitoring
-Crypto & Stock market data
-Weather forecast
-Weekly menu generator
-Telegram notifications

## Tech Stack

Python
pandas
gspread
requests
argparse
ThreadPoolExecutor

## Usage

Run the daily report:

python -m scripts.daily_brief


Custom period:

python -m scripts.daily_brief --from 2026-03-04 --to 2026-4-26