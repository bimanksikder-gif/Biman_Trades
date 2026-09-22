"""Build the trading suggestions dashboard as a standalone HTML file.

Run this file directly and open Trades/html/Trading_Dashboard.html in a browser.
The dashboard reuses the data collectors from the existing intraday and GFS scripts.
"""

from datetime import datetime
import html
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
INTRADAY_DIR = SCRIPT_DIR.parent / "DB_Update_py"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
if str(INTRADAY_DIR) not in sys.path:
    sys.path.insert(0, str(INTRADAY_DIR))

import Intraday_Open_H_L
# import Prepare_GFS_HTML  # Re-enable when the GFS section is ready.

OUTPUT_HTML = SCRIPT_DIR.parent / "templates" / "Trading_Dashboard.html"


def escape(value):
    return html.escape("" if value is None else str(value))


def format_number(value, decimals=2):
    if value is None or value == "":
        return "-"
    try:
        return f"{float(value):,.{decimals}f}"
    except (TypeError, ValueError):
        return str(value)


def get_dashboard_data():
    buy_rows, sell_rows = Intraday_Open_H_L.prepare_itraday_stock_list()
    # gfs_rows = Prepare_GFS_HTML.build_report_rows()
    return buy_rows, sell_rows, None


def intraday_table(rows, table_id, direction):
    headers = [
        ("symbol", "Stock"),
        ("success", "Success rate"),
        ("gap", "Open H/L gap"),
        ("change", "Today change"),
        ("market_cap", "Market cap"),
        ("price", "Price"),
    ]
    body = []
    for row in rows:
        symbol, _, success, gap, change, market_cap, price = row
        cells = [
            f'<td class="symbol">{escape(symbol)}</td>',
            f'<td data-value="{escape(success)}">{format_number(success)}%</td>',
            f'<td data-value="{escape(gap)}">{format_number(gap)}%</td>',
            f'<td data-value="{escape(change)}" class="change">{format_number(change)}%</td>',
            f'<td data-value="{escape(market_cap)}">{format_number(market_cap, 0)}</td>',
            f'<td data-value="{escape(price)}">{format_number(price)}</td>',
        ]
        body.append(f'<tr data-direction="{direction}">{"".join(cells)}</tr>')

    return table_markup(table_id, headers, body, f"No {direction.lower()} suggestions today.")


def gfs_table(rows):
    headers = [
        ("symbol", "Stock"),
        ("monthly_rsi_14", "Monthly RSI"),
        ("weekly_rsi_14", "Weekly RSI"),
        ("daily_rsi_14", "Daily RSI"),
        ("weekly_atr", "Weekly ATR"),
        ("monthly_atr", "Monthly ATR"),
        ("weekly_volume", "Weekly volume"),
        ("last_price", "Last price"),
        ("daily_volume_7d", "7D volume"),
        ("daily_volume_ema_14", "14D volume EMA"),
    ]
    body = []
    for row in rows:
        cells = []
        for key, _ in headers:
            value = row.get(key)
            css_class = "symbol" if key == "symbol" else ""
            display = value if key == "symbol" else format_number(value)
            cells.append(f'<td class="{css_class}">{escape(display)}</td>')
        body.append(f'<tr>{"".join(cells)}</tr>')

    return table_markup("gfs-table", headers, body, "No GFS candidates today.")


def table_markup(table_id, headers, body, empty_message):
    header_cells = []
    filter_cells = []
    for index, (_, label) in enumerate(headers):
        header_cells.append(
            f'<th data-column="{index}" onclick="sortTable(\'{table_id}\', {index})">'
            f'{escape(label)} <span class="sort-mark">↕</span></th>'
        )
        filter_cells.append(
            f'<th><input aria-label="Filter {escape(label)}" data-filter-column="{index}" '
            f'placeholder="Filter" oninput="filterTable(\'{table_id}\')"></th>'
        )

    empty_row = f'<tr class="empty-row"><td colspan="{len(headers)}">{escape(empty_message)}</td></tr>'
    rows = "".join(body) or empty_row
    return f"""
    <div class="table-wrap">
        <table id="{escape(table_id)}" class="data-table">
            <thead>
                <tr class="filter-row">{"".join(filter_cells)}</tr>
                <tr>{"".join(header_cells)}</tr>
            </thead>
            <tbody>{rows}</tbody>
        </table>
    </div>
    """


def build_html(buy_rows, sell_rows, gfs_rows):
    generated_at = datetime.now().strftime("%d %b %Y, %I:%M %p")
    total_intraday = len(buy_rows) + len(sell_rows)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Trading Suggestions Dashboard</title>
    <style>
        :root {{
            --ink: #16251f;
            --muted: #6d7b74;
            --line: #dfe7df;
            --paper: #f6f8f3;
            --panel: #ffffff;
            --green: #147d5a;
            --green-soft: #e7f5ee;
            --red: #c6504d;
            --red-soft: #fff0ee;
            --gold: #c68a36;
            --shadow: 0 10px 35px rgba(27, 57, 41, .08);
        }}
        * {{ box-sizing: border-box; }}
        body {{ margin: 0; color: var(--ink); background: var(--paper); font-family: Georgia, 'Times New Roman', serif; }}
        .shell {{ max-width: 1480px; margin: 0 auto; padding: 28px clamp(16px, 3vw, 42px) 60px; }}
        .masthead {{ display: flex; align-items: end; justify-content: space-between; gap: 24px; padding: 8px 0 28px; border-bottom: 1px solid var(--line); }}
        .eyebrow {{ margin: 0 0 8px; color: var(--green); font: 700 11px/1.2 Arial, sans-serif; letter-spacing: .14em; text-transform: uppercase; }}
        h1 {{ margin: 0; font-size: clamp(30px, 4vw, 54px); line-height: .98; font-weight: 500; letter-spacing: 0; }}
        .stamp {{ color: var(--muted); font: 12px/1.5 Arial, sans-serif; text-align: right; }}
        .metrics {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: 24px 0 34px; }}
        .metric {{ padding: 18px 20px; background: var(--panel); border: 1px solid var(--line); box-shadow: var(--shadow); }}
        .metric-label {{ color: var(--muted); font: 700 10px/1.2 Arial, sans-serif; letter-spacing: .1em; text-transform: uppercase; }}
        .metric-value {{ display: block; margin-top: 7px; font-size: 30px; }}
        .metric.buy .metric-value {{ color: var(--green); }}
        .metric.sell .metric-value {{ color: var(--red); }}
        .section-heading {{ display: flex; align-items: baseline; justify-content: space-between; gap: 16px; margin: 0 0 13px; }}
        h2 {{ margin: 0; font-size: 25px; font-weight: 500; }}
        .section-note {{ color: var(--muted); font: 12px Arial, sans-serif; }}
        .signal-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; }}
        .panel {{ min-width: 0; margin-bottom: 30px; padding: 20px; background: var(--panel); border: 1px solid var(--line); box-shadow: var(--shadow); }}
        .panel.buy {{ border-top: 4px solid var(--green); }}
        .panel.sell {{ border-top: 4px solid var(--red); }}
        .panel.gfs {{ border-top: 4px solid var(--gold); }}
        .table-wrap {{ overflow-x: auto; }}
        .data-table {{ width: 100%; border-collapse: collapse; font: 12px/1.35 Arial, sans-serif; white-space: nowrap; }}
        .data-table th, .data-table td {{ padding: 11px 10px; border-bottom: 1px solid var(--line); text-align: right; }}
        .data-table th:first-child, .data-table td:first-child {{ text-align: left; }}
        .data-table th {{ color: var(--muted); font-size: 10px; letter-spacing: .06em; text-transform: uppercase; cursor: pointer; user-select: none; }}
        .data-table th:hover {{ color: var(--green); }}
        .data-table tbody tr:hover {{ background: #f8fbf8; }}
        .data-table .symbol {{ font-weight: 700; color: var(--ink); }}
        .data-table .change {{ font-weight: 700; }}
        .filter-row th {{ padding: 0 4px 10px; cursor: default; }}
        .filter-row input {{ width: 100%; min-width: 72px; padding: 7px 8px; border: 1px solid var(--line); border-radius: 2px; color: var(--ink); background: #fbfcfa; font: 11px Arial, sans-serif; }}
        .filter-row input:focus {{ outline: 2px solid #b9dfc9; border-color: var(--green); }}
        .sort-mark {{ color: #aab8b0; font-size: 12px; }}
        .empty-row td {{ padding: 28px 10px; color: var(--muted); text-align: center !important; }}
        .future-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
        .future-slot {{ min-height: 120px; padding: 18px; border: 1px dashed #cbd8ce; background: #fbfcfa; }}
        .future-slot strong {{ display: block; margin-bottom: 8px; font-size: 15px; font-weight: 500; }}
        .future-slot span {{ color: var(--muted); font: 11px/1.45 Arial, sans-serif; }}
        footer {{ margin-top: 36px; color: var(--muted); font: 11px Arial, sans-serif; }}
        @media (max-width: 850px) {{
            .masthead {{ align-items: start; flex-direction: column; }}
            .stamp {{ text-align: left; }}
            .metrics {{ grid-template-columns: repeat(2, 1fr); }}
            .signal-grid, .future-grid {{ grid-template-columns: 1fr; }}
        }}
        @media (max-width: 480px) {{ .shell {{ padding-inline: 12px; }} .panel {{ padding: 14px; }} .metrics {{ gap: 8px; }} .metric {{ padding: 14px; }} .metric-value {{ font-size: 25px; }} }}
    </style>
</head>
<body>
    <main class="shell">
        <header class="masthead">
            <div>
                <p class="eyebrow">Market intelligence · NSE equity</p>
                <h1>Trading suggestions</h1>
            </div>
            <div class="stamp">Updated {escape(generated_at)}<br>Open-high / open-low tolerance: 0.14%</div>
        </header>

        <section class="metrics" aria-label="Dashboard summary">
            <div class="metric buy"><span class="metric-label">Buy signals</span><strong class="metric-value">{len(buy_rows)}</strong></div>
            <div class="metric sell"><span class="metric-label">Sell signals</span><strong class="metric-value">{len(sell_rows)}</strong></div>
            <div class="metric"><span class="metric-label">Intraday candidates</span><strong class="metric-value">{total_intraday}</strong></div>
        </section>

        <section class="signal-grid" aria-label="Intraday signals">
            <article class="panel buy">
                <div class="section-heading"><h2>Open = low · Buy</h2><span class="section-note">Momentum from the open</span></div>
                {intraday_table(buy_rows, "buy-table", "BUY")}
            </article>
            <article class="panel sell">
                <div class="section-heading"><h2>Open = high · Sell</h2><span class="section-note">Weakness from the open</span></div>
                {intraday_table(sell_rows, "sell-table", "SELL")}
            </article>
        </section>

        <!-- GFS section intentionally disabled; restore it with gfs_table(gfs_rows) when ready. -->

        <section class="panel">
            <div class="section-heading"><h2>Additional strategy tables</h2><span class="section-note">Reserved dashboard space</span></div>
            <div class="future-grid">
                <div class="future-slot"><strong>BTST candidates</strong><span>Reserved for the next signal source.</span></div>
                <div class="future-slot"><strong>Sector strength</strong><span>Reserved for sector and industry rankings.</span></div>
                <div class="future-slot"><strong>Risk watch</strong><span>Reserved for volatility, liquidity, and event alerts.</span></div>
            </div>
        </section>

        <footer>Generated by dashboard_HTML.py · Data is for research and decision support.</footer>
    </main>
    <script>
        function numericValue(text) {{
            const value = String(text || '').replace(/[,%$\\s]/g, '');
            const number = Number.parseFloat(value);
            return Number.isFinite(number) ? number : null;
        }}

        function matches(text, term) {{
            const wanted = String(term || '').trim().toLowerCase();
            if (!wanted) return true;
            const number = numericValue(text);
            const range = wanted.match(/^(-?\\d+(?:\\.\\d+)?)\\s*-\\s*(-?\\d+(?:\\.\\d+)?)$/);
            if (range && number !== null) return number >= Math.min(Number(range[1]), Number(range[2])) && number <= Math.max(Number(range[1]), Number(range[2]));
            const operator = wanted.match(/^(>=|<=|>|<)\\\\s*(-?\\d+(?:\\.\\d+)?)$/);
            if (operator && number !== null) {{
                const limit = Number(operator[2]);
                return operator[1] === '>=' ? number >= limit : operator[1] === '<=' ? number <= limit : operator[1] === '>' ? number > limit : number < limit;
            }}
            return String(text || '').toLowerCase().includes(wanted);
        }}

        function filterTable(tableId) {{
            const table = document.getElementById(tableId);
            const filters = table.querySelectorAll('[data-filter-column]');
            table.querySelectorAll('tbody tr:not(.empty-row)').forEach(row => {{
                row.style.display = Array.from(filters).every(input => matches(row.cells[input.dataset.filterColumn].innerText, input.value)) ? '' : 'none';
            }});
        }}

        function sortTable(tableId, column) {{
            const table = document.getElementById(tableId);
            const body = table.tBodies[0];
            const rows = Array.from(body.querySelectorAll('tr:not(.empty-row)'));
            const descending = table.dataset.sortColumn == column && table.dataset.sortDirection === 'asc';
            rows.sort((left, right) => {{
                const a = numericValue(left.cells[column].dataset.value || left.cells[column].innerText);
                const b = numericValue(right.cells[column].dataset.value || right.cells[column].innerText);
                const result = a !== null && b !== null ? a - b : left.cells[column].innerText.localeCompare(right.cells[column].innerText);
                return descending ? -result : result;
            }});
            rows.forEach(row => body.appendChild(row));
            table.dataset.sortColumn = column;
            table.dataset.sortDirection = descending ? 'desc' : 'asc';
        }}
    </script>
</body>
</html>
"""


def write_dashboard(output_path=OUTPUT_HTML):
    buy_rows, sell_rows, gfs_rows = get_dashboard_data()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(build_html(buy_rows, sell_rows, gfs_rows), encoding="utf-8")
    print(f"Wrote dashboard to {output_path}")
    return output_path


if __name__ == "__main__":
    write_dashboard()
