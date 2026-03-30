from datetime import datetime, date
import calendar
import locale
import logging

from modules.config import crypto_map, REPORTS_DIR

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────

def format_price(price):
    """Format a price number for display."""
    if price is None:
        return "N/A"
    if price > 1000:
        return f"{price:,.0f}"
    return f"{price:.2f}"


def format_change(change):
    """Return (icon, formatted_change_string) for a % change value."""
    if change is None:
        return "➖", "(N/A)"
    if change > 0:
        icon = "🔺"
    elif change < 0:
        icon = "🔻"
    else:
        icon = "➖"
    return icon, f"({change:+.2f}%)"


def _set_greek_locale():
    """Try to set Greek locale for date formatting, fail silently."""
    for loc in ("el_GR.UTF-8", "greek", ""):
        try:
            locale.setlocale(locale.LC_TIME, loc)
            return
        except locale.Error:
            continue


def _month_progress(year, month):
    """Return (day_for_progress, days_in_month, remaining_days, month_progress_ratio)."""
    today = date.today()
    days_in_month = calendar.monthrange(year, month)[1]

    if today.year == year and today.month == month:
        day_for_progress = today.day
    else:
        day_for_progress = days_in_month

    remaining_days = days_in_month - day_for_progress
    month_progress = day_for_progress / days_in_month

    return day_for_progress, days_in_month, remaining_days, month_progress


def _range_progress(from_date, to_date):
    """Return (elapsed_days, total_days, remaining_days, progress_ratio) for custom range."""
    today = date.today()

    total_days = (to_date - from_date).days + 1
    if total_days <= 0:
        total_days = 1

    if today < from_date:
        elapsed_days = 0
    elif today > to_date:
        elapsed_days = total_days
    else:
        elapsed_days = (today - from_date).days + 1

    remaining_days = max(0, total_days - elapsed_days)
    progress_ratio = elapsed_days / total_days if total_days > 0 else 1

    return elapsed_days, total_days, remaining_days, progress_ratio


def _build_period_label(year=None, month=None, mode="current", from_date=None, to_date=None):
    if mode == "range" and from_date is not None and to_date is not None:
        return f"{from_date.strftime('%d/%m/%Y')} → {to_date.strftime('%d/%m/%Y')}"

    today = date.today()
    if year is None or month is None:
        year, month = today.year, today.month

    return f"{year}-{month:02d}"


# ─────────────────────────────────────────
# Sections
# ─────────────────────────────────────────

def build_header_section(year=None, month=None):
    _set_greek_locale()
    now = datetime.now()
    date_str = now.strftime("%A, %d %B %Y")

    return [
        "🧠 DAILY BRIEF",
        f"📅 {date_str}",
        "",
    ]


def build_overview_section(
    income_stats,
    stats,
    year=None,
    month=None,
    mode="current",
    from_date=None,
    to_date=None,
):
    """
    Ενιαίο section: έσοδα, έξοδα, αποταμίευση, υπόλοιπο.
    """
    lines = []

    period_label = _build_period_label(
        year=year,
        month=month,
        mode=mode,
        from_date=from_date,
        to_date=to_date,
    )

    total_income = income_stats.get("Συνολικά Έσοδα", 0)
    total_expense = stats.get("Συνολικά Έξοδα", 0)
    savings = stats.get("Κατηγορία", {}).get("Αποταμίευση", 0)
    balance = total_income - total_expense
    balance_icon = "🟢" if balance >= 0 else "🔴"

    lines += [
        f"💰 ΟΙΚΟΝΟΜΙΚΗ ΣΥΝΟΨΗ — {period_label}",
        "━━━━━━━━━━━━━━━━━━━━━━━━━",
        "",
        f"📥 Έσοδα:        {total_income:>8.2f}€",
        f"📤 Έξοδα:        {total_expense:>8.2f}€",
    ]

    if savings == 0:
        lines.append(f"🏦 Αποταμίευση:  {savings:>8.2f}€  ⚠️ Μηδενική")
    else:
        lines.append(f"🏦 Αποταμίευση:  {savings:>8.2f}€")

    lines += [
        f"{'─' * 26}",
        f"{balance_icon} Υπόλοιπο:      {balance:>+8.2f}€",
        "",
    ]

    by_source = income_stats.get("Πηγή", {})
    if len(by_source) > 1:
        lines.append("  Έσοδα ανά πηγή:")
        for source, amount in by_source.items():
            pct = (amount / total_income * 100) if total_income else 0
            lines.append(f"  {source:<10} {amount:>8.2f}€ ({pct:.0f}%)")
        lines.append("")

    lines += ["━━━━━━━━━━━━━━━━━━━━━━━━━", ""]
    return lines


def build_budget_section(
    stats,
    budget_status,
    year=None,
    month=None,
    mode="current",
    from_date=None,
    to_date=None,
):
    lines = []

    if mode == "range" and from_date is not None and to_date is not None:
        _, total_days, remaining_days, _ = _range_progress(from_date, to_date)
        period_line = f"🗓 Περίοδος: {from_date.strftime('%d/%m')} → {to_date.strftime('%d/%m')}"
        helper_line = f"📆 Σύνολο ημερών: {total_days}  |  Μένουν: {remaining_days}"
    else:
        today = date.today()
        if year is None or month is None:
            year, month = today.year, today.month

        _, _, remaining_days, _ = _month_progress(year, month)
        period_line = f"🗓 Μένουν {remaining_days} μέρες στο μήνα"
        helper_line = None

    lines += [
        "📊 BUDGET ΚΑΤΗΓΟΡΙΩΝ",
        "━━━━━━━━━━━━━━━━━━━━━━━━━",
        period_line,
    ]

    if helper_line:
        lines.append(helper_line)

    lines.append("")

    has_alerts = any(d["status"] != "OK" for d in budget_status.values())

    if not has_alerts:
        lines.append("✅ Όλες οι κατηγορίες εντός budget")
    else:
        for category, data in budget_status.items():
            if data["status"] == "OK":
                continue

            actual = data["actual"]
            budget = data["budget"]
            diff = data["difference"]
            status = data["status"]

            if status == "OVER":
                icon = "🔴"
            elif status == "NO_BUDGET":
                icon = "⚪"
            else:
                icon = "🟡"

            budget_str = f"{budget:.2f}€" if budget is not None else "--"
            diff_str = f"{diff:+.2f}€" if diff is not None else "--"

            lines.append(f"{icon} {category}")
            lines.append(f"   {actual:.2f}€ / {budget_str}  ({diff_str})")

            if budget is not None and budget > 0:
                ratio = actual / budget
                bar_length = 16
                filled = max(0, min(int(ratio * bar_length), bar_length))
                bar = "█" * filled + "░" * (bar_length - filled)
                lines.append(f"   {bar} {ratio * 100:.0f}%")

                if remaining_days > 0:
                    daily_limit = (budget - actual) / remaining_days
                    if daily_limit > 0:
                        lines.append(f"   💡 {daily_limit:.2f}€/μέρα διαθέσιμα")
                    else:
                        lines.append("   ⛔ Budget εξαντλήθηκε")

            lines.append("")

    lines += ["━━━━━━━━━━━━━━━━━━━━━━━━━", ""]
    return lines


def build_markets_section(stocks_data, crypto_data):
    lines = [
        "📈 ΑΓΟΡΕΣ",
        "━━━━━━━━━━━━━━━━━━━━━━━━━",
        "",
    ]

    for name, data in stocks_data.items():
        icon, change_text = format_change(data.get("change_pct"))
        price_text = format_price(data.get("price"))
        lines.append(f"{icon} {name:<10} {price_text:>10}$  {change_text}")

    lines.append("")

    changes = []
    for coin_id in crypto_map:
        data = crypto_data.get(coin_id)
        if not data:
            continue

        symbol = crypto_map.get(coin_id, coin_id)
        price = data.get("eur")
        change = data.get("eur_24h_change")

        if change is not None:
            changes.append((coin_id, change))

        icon, change_text = format_change(change)
        price_text = format_price(price)
        lines.append(f"{icon} {symbol:<10} {price_text:>10}€  {change_text}")

    if changes:
        mover_coin, mover_change = max(changes, key=lambda x: abs(x[1]))
        mover_symbol = crypto_map.get(mover_coin, mover_coin)
        lines += ["", f"🔥 Biggest move: {mover_symbol} ({mover_change:+.2f}%)"]

    lines += ["", "━━━━━━━━━━━━━━━━━━━━━━━━━", ""]
    return lines


def build_weather_section(weather_data, city="Ηράκλειο Αττικής"):
    weather_emojis = {
        "σποραδικές νεφώσεις": "🌤",
        "αυξημένες νεφώσεις": "🌥",
        "καθαρός ουρανός": "☀️",
        "λίγες νεφώσεις": "🌤",
        "συννεφιά": "☁️",
        "βροχή": "🌧",
        "ελαφριά βροχή": "🌦",
        "καταιγίδα": "⛈",
        "χιόνι": "❄️",
        "ομίχλη": "🌫",
    }

    lines = [
        f"☁️ ΚΑΙΡΟΣ — {city}",
        "━━━━━━━━━━━━━━━━━━━━━━━━━",
        "",
    ]

    forecast_by_day = {}
    for item in weather_data.get("list", []):
        dt_txt = item["dt_txt"]
        date_txt, time = dt_txt.split()

        if time == "12:00:00" and date_txt not in forecast_by_day:
            desc = item["weather"][0]["description"].lower()
            emoji = weather_emojis.get(desc, "☁️")
            forecast_by_day[date_txt] = {
                "emoji": emoji,
                "temp": round(item["main"]["temp"]),
                "desc": item["weather"][0]["description"].capitalize(),
            }

    day_labels = ["Σήμερα", "Αύριο"]
    for i, (_, info) in enumerate(list(forecast_by_day.items())[:2]):
        label = day_labels[i] if i < len(day_labels) else f"Μέρα {i + 1}"
        lines.append(f"{label:<8} {info['emoji']}  {info['temp']}°C  {info['desc']}")

    lines += ["", "━━━━━━━━━━━━━━━━━━━━━━━━━", ""]
    return lines


# ─────────────────────────────────────────
# Main builder
# ─────────────────────────────────────────

def build_report(
    stats,
    income_stats,
    budget_status,
    crypto_data,
    stocks_data,
    weather_data,
    year=None,
    month=None,
    is_current=False,
    city="Ηράκλειο Αττικής",
    mode="current",
    from_date=None,
    to_date=None,
):
    sections = [
        build_header_section(year, month),
        build_overview_section(
            income_stats,
            stats,
            year=year,
            month=month,
            mode=mode,
            from_date=from_date,
            to_date=to_date,
        ),
        build_budget_section(
            stats,
            budget_status,
            year=year,
            month=month,
            mode=mode,
            from_date=from_date,
            to_date=to_date,
        ),
    ]

    if is_current:
        sections.append(build_markets_section(stocks_data, crypto_data))
        sections.append(build_weather_section(weather_data, city=city))

    lines = []
    for section in sections:
        lines.extend(section)

    return "\n".join(lines)


# ─────────────────────────────────────────
# Persistence
# ─────────────────────────────────────────

def save_md(report_text):
    REPORTS_DIR.mkdir(exist_ok=True)
    today_str = datetime.now().strftime("%Y-%m-%d")
    file_path = REPORTS_DIR / f"daily_brief_{today_str}.md"

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(report_text)

    logger.info(f"Report saved to {file_path}")