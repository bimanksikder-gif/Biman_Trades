"""Create a filterable intraday-indicators HTML report from PostgreSQL data."""

from datetime import datetime
from html import escape
from pathlib import Path

import psycopg2

import config
import Intraday_Indicators_Prepare


DB_CONFIG = config.DB_CONFIG
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "templates" / "Intraday_Indicators.html"

# The lists returned by Intraday_Indicators_Prepare.gather_indicators().
FIVE_MINUTE_LABELS = [
    "RSI (15)", "RSI Cross", "EMA Cross", "Volume Signal", "BB Signal",
    "EMA Distance %", "BB Distance %", "Candle Signal", "Candle Type", "OI Change %",
]
FIFTEEN_MINUTE_LABELS = FIVE_MINUTE_LABELS[:-1]
DAILY_LABELS = FIVE_MINUTE_LABELS


def get_stock_candidates():
    """Return NSE equity symbols and their Dhan security IDs."""
    query = """
        SELECT exch_seg, dhan_sec_id, symbol
        FROM symbols
        WHERE exch_seg = 'NSE_EQ' --and tag1 = 'NIFTY50' and symbol='HDFCBANK'
        ORDER BY symbol
    """
    with psycopg2.connect(**DB_CONFIG) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()

def get_long_term(symbol:str):
    """Return Long term indicators"""
    query = """
        select l.symbol, l.nse_index, l.tag1, l.monthly_rsi_14, l.weekly_rsi_14, l.daily_ema_100
        from stock_longterm l
        WHERE l.symbol = %s
    """
    with psycopg2.connect(**DB_CONFIG) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, (symbol,))
            return cursor.fetchall()

def get_recent_high_low(symbol:str):
    """Return latest high low"""
    query = """
        SELECT h.price, h.high_low, h.trend, h.dates
        FROM symbol_high_low h
        WHERE h.symbol = %s
        ORDER BY h.dates DESC
        LIMIT 4;
    """
    with psycopg2.connect(**DB_CONFIG) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, (symbol,))
            return cursor.fetchall()


def display_value(value):
    """Make each indicator value safe and readable in HTML."""
    if isinstance(value, list):
        return ", ".join(display_value(item) for item in value) or "-"
    # NumPy/Pandas values can return an array from ``value == ""``.
    # Check only strings for an empty value, so that array is never used as
    # a single True/False condition.
    if value is None or (isinstance(value, str) and value == ""):
        return "-"
    if isinstance(value, float):
        return f"{value:.2f}"
    if isinstance(value, tuple):
        formatted_items = [display_value(item) for item in value]
        return ", ".join(item for item in formatted_items if item != "-") or "-"
    return str(value)


def indicator_cell(labels, values):
    """Build one timeframe cell containing every returned indicator."""
    values = [] if values is None else values
    lines = []
    for index, label in enumerate(labels):
        value = display_value(values[index]) if index < len(values) else "-"
        lines.append(
            '<div class="indicator"><span class="label">{}</span><span class="value">{}</span></div>'.format(
                escape(label), escape(value)
            )
        )
    return "".join(lines)


def build_long_term_cell(ltp, long_term, high_low):
    """Build the Long Term cell, including the latest four price levels."""
    summary = long_term[0] if long_term else None
    if summary:
        _, nse_index, tag1, monthly_rsi, weekly_rsi, daily_ema_100 = summary
        summary_html = "".join([
            '<div class="ltp"><span>LTP</span><strong>{}</strong></div>'.format(escape(display_value(ltp))),
            '<div class="section-title">Long-term</div>',
            '<div class="indicator"><span class="label">Index</span><span class="value">{}</span></div>'.format(escape(display_value(nse_index))),
            '<div class="indicator"><span class="label">Tag</span><span class="value">{}</span></div>'.format(escape(display_value(tag1))),
            '<div class="indicator"><span class="label">Monthly RSI (14)</span><span class="value">{}</span></div>'.format(escape(display_value(monthly_rsi))),
            '<div class="indicator"><span class="label">Weekly RSI (14)</span><span class="value">{}</span></div>'.format(escape(display_value(weekly_rsi))),
            '<div class="indicator"><span class="label">Daily EMA (100)</span><span class="value">{}</span></div>'.format(escape(display_value(daily_ema_100))),
        ])
    else:
        summary_html = '<div class="ltp"><span>LTP</span><strong>{}</strong></div><div class="muted">No long-term data.</div>'.format(
            escape(display_value(ltp))
        )

    level_rows = []
    for price, high_low_type, trend, level_date in high_low:
        level_rows.append(
            '<div class="level-row">'
            '<span class="level-type">{}</span>'
            '<span class="level-price">{}</span>'
            '<span class="level-trend">{}</span>'
            '<span class="level-date">{}</span>'
            '</div>'.format(
                escape(display_value(high_low_type)),
                escape(display_value(price)),
                escape(display_value(trend)),
                escape(display_value(level_date)),
            )
        )

    levels_html = "".join(level_rows) if level_rows else '<div class="muted">No recent high/low levels.</div>'
    return f'{summary_html}<div class="section-title levels-title">Recent High / Low</div>{levels_html}'


def build_html(report_rows, generated_at):
    rows_html = []
    for symbol, indicators, error in report_rows:
        symbol_html = escape(symbol, quote=True)
        if error:
            error_cell = f'<div class="error">{escape(error)}</div>'
            five_minute = fifteen_minute = daily = long_term_html = error_cell
        else:
            five_minute = indicator_cell(FIVE_MINUTE_LABELS, indicators.get("Fivemin"))
            fifteen_minute = indicator_cell(FIFTEEN_MINUTE_LABELS, indicators.get("Fifteenmin"))
            daily = indicator_cell(DAILY_LABELS, indicators.get("Day"))
            long_term = get_long_term(symbol)
            high_low = get_recent_high_low(symbol)
            long_term_html = build_long_term_cell(indicators.get("LTP"), long_term, high_low)

        rows_html.append(f"""
            <tr data-symbol="{symbol_html}">
                <td class="symbol">{symbol_html}</td>
                <td>{five_minute}</td>
                <td>{fifteen_minute}</td>
                <td>{daily}</td>
                <td>{long_term_html}</td>
            </tr>
        """)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Intraday Indicators</title>
<style>
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: #f2f6fb; color: #1f2937; font-family: Arial, sans-serif; }}
    .page {{ max-width: 1800px; margin: auto; padding: 24px; }}
    h1 {{ margin: 0; color: #123b63; }}
    .subtext {{ margin: 7px 0 20px; color: #64748b; }}
    #symbolFilter {{ width: min(380px, 100%); padding: 11px 14px; border: 1px solid #b8c8d9; border-radius: 8px; font-size: 15px; }}
    .table-wrap {{ margin-top: 16px; max-height: calc(100vh - 180px); overflow: auto; background: white; border: 1px solid #d7e2ed; border-radius: 10px; }}
    table {{ width: 100%; min-width: 1550px; border-collapse: collapse; }}
    th, td {{ padding: 13px; text-align: left; vertical-align: top; border-bottom: 1px solid #e5edf5; }}
    th {{ position: sticky; top: 0; z-index: 2; background: #123b63; color: white; font-size: 16px; }}
    th:first-child, .symbol {{ position: sticky; left: 0; z-index: 1; }}
    th:first-child {{ z-index: 3; }}
    .symbol {{ min-width: 130px; background: #f8fbff; color: #123b63; font-weight: bold; }}
    tbody tr:nth-child(even) td {{ background: #fbfdff; }}
    tbody tr:hover td {{ background: #eaf4ff; }}
    tbody tr:hover .symbol {{ background: #eaf4ff; }}
    .indicator {{ display: flex; gap: 10px; justify-content: space-between; padding: 5px 0; border-bottom: 1px dashed #e0e8f0; font-size: 13px; }}
    .indicator:last-child {{ border-bottom: 0; }}
    .label {{ color: #64748b; white-space: nowrap; }}
    .value {{ max-width: 250px; color: #172b4d; font-weight: 600; text-align: right; overflow-wrap: anywhere; }}
    .error {{ color: #b42318; font-weight: 600; }}
    .section-title {{ margin: 2px 0 7px; color: #123b63; font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; }}
    .ltp {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; padding: 8px 10px; background: #e6f4ff; border-left: 4px solid #1677c8; border-radius: 5px; color: #123b63; }}
    .ltp strong {{ font-size: 16px; }}
    .levels-title {{ margin-top: 12px; }}
    .level-row {{ display: grid; grid-template-columns: 54px 70px 1fr; gap: 6px; padding: 6px 0; border-bottom: 1px dashed #e0e8f0; font-size: 12px; }}
    .level-type {{ color: #123b63; font-weight: 700; text-transform: capitalize; }}
    .level-price {{ font-weight: 700; text-align: right; }}
    .level-trend {{ color: #526b84; overflow-wrap: anywhere; }}
    .level-date {{ grid-column: 1 / -1; color: #7b8a9a; font-size: 11px; }}
    .muted {{ color: #7b8a9a; font-size: 13px; }}
    #noResults {{ display: none; padding: 20px; color: #64748b; }}
</style>
</head>
<body>
<main class="page">
    <h1>Intraday Indicators</h1>
    <p class="subtext">Generated {escape(generated_at)} · {len(report_rows)} symbols</p>
    <input id="symbolFilter" type="search" placeholder="Filter by symbol..." autofocus>
    <div class="table-wrap">
        <table>
            <thead><tr><th>Symbol</th><th>5 min</th><th>15 min</th><th>Daily</th><th>Long Term</th></tr></thead>
            <tbody>{''.join(rows_html)}</tbody>
        </table>
        <div id="noResults">No matching symbols found.</div>
    </div>
</main>
<script>
const filter = document.getElementById('symbolFilter');
const rows = [...document.querySelectorAll('tbody tr')];
const noResults = document.getElementById('noResults');
filter.addEventListener('input', () => {{
    const search = filter.value.trim().toLowerCase();
    let visible = 0;
    rows.forEach(row => {{
        const matches = row.dataset.symbol.toLowerCase().includes(search);
        row.hidden = !matches;
        if (matches) visible++;
    }});
    noResults.style.display = visible ? 'none' : 'block';
}});
</script>
</body>
</html>"""


def main():
    candidates = get_stock_candidates()
    report_rows = []

    for exchange_segment, security_id, symbol in candidates:
        print(f"Processing {symbol}...")
        try:
            indicators = Intraday_Indicators_Prepare.gather_indicators(exchange_segment, str(security_id))
            if indicators is None:
                report_rows.append((symbol, None, "No market data returned."))
            else:
                report_rows.append((symbol, indicators, None))
        except Exception as error:
            print(f"Skipped {symbol}: {error}")
            report_rows.append((symbol, None, str(error)))

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now().strftime("%d %b %Y, %I:%M %p")
    OUTPUT_FILE.write_text(build_html(report_rows, generated_at), encoding="utf-8")
    print(f"Created {OUTPUT_FILE} with {len(report_rows)} symbols.")


main()
