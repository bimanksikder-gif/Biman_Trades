"""Create Stock_Fundamentals.html from the PostgreSQL stock_fundamentals table."""

from datetime import date, datetime
from decimal import Decimal
from html import escape
from pathlib import Path
import sys

sys.path.append(r"d:\Trade\Algo-Trade\Django-app\trade_venv1\Biman_Trades\Trades\py-codes")
import config
# import Indicators_Prepare  # Kept with the project's standard database configuration.

import psycopg2
from psycopg2.extras import execute_values

DB_CONFIG = config.DB_CONFIG

# OUTPUT_FILE = Path(__file__).with_name("Stock_Fundamentals.html")
# path = "D:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\html\\"
# OUTPUT_FILE = Path(path).with_name("Stock_Fundamentals.html")
OUTPUT_FILE = Path(r"D:\Trade\Algo-Trade\Django-app\trade_venv1\Biman_Trades\Trades\templates\Stock_Fundamentals.html")

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def get_stock_fundamentals():
    """Return all table columns and rows, ordered by symbol when available."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM stock_fundamentals ORDER BY symbol")
            columns = [column.name for column in cursor.description]
            rows = cursor.fetchall()
    return columns, rows

def display_value(value):
    """Convert database values safely to text for the HTML table."""
    if value is None:
        return ""
    if isinstance(value, (datetime, date)):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, Decimal):
        return f"{value:,.2f}"
    return str(value)


def build_html(columns, rows):
    symbol_index = next((index for index, name in enumerate(columns)
                         if name.lower() == "symbol"), None)
    header_cells = "".join(f"<th>{escape(str(column))}</th>" for column in columns)
    body_rows = []

    for row in rows:
        symbol = "" if symbol_index is None else display_value(row[symbol_index])
        cells = "".join(f"<td>{escape(display_value(value))}</td>" for value in row)
        body_rows.append(f'<tr data-symbol="{escape(symbol, quote=True)}">{cells}</tr>')

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stock Fundamentals</title>
<style>
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: Arial, sans-serif; background: #f4f7fb; color: #1f2937; }}
    .page {{ max-width: 1600px; margin: 0 auto; padding: 24px; }}
    h1 {{ margin: 0 0 18px; color: #163b65; }}
    #symbolFilter {{ width: min(360px, 100%); padding: 11px 14px; border: 1px solid #b9c7d8; border-radius: 7px; font-size: 15px; }}
    .table-wrap {{ margin-top: 18px; max-height: calc(100vh - 145px); overflow: auto; background: white; border: 1px solid #d9e1ea; border-radius: 8px; }}
    table {{ width: 100%; border-collapse: collapse; white-space: nowrap; }}
    th, td {{ padding: 11px 14px; text-align: left; border-bottom: 1px solid #e6ebf1; }}
    th {{ position: sticky; top: 0; z-index: 1; background: #163b65; color: white; text-transform: capitalize; }}
    tbody tr:nth-child(even) {{ background: #f8fbff; }}
    tbody tr:hover {{ background: #e6f1ff; }}
    #noResults {{ display: none; padding: 20px; color: #64748b; }}
</style>
</head>
<body>
<main class="page">
    <h1>Stock Fundamentals</h1>
    <input id="symbolFilter" type="search" placeholder="Filter by symbol..." autofocus>
    <div class="table-wrap">
        <table>
            <thead><tr>{header_cells}</tr></thead>
            <tbody>{''.join(body_rows)}</tbody>
        </table>
        <div id="noResults">No matching symbols found.</div>
    </div>
</main>
<script>
const filter = document.getElementById('symbolFilter');
const rows = [...document.querySelectorAll('tbody tr')];
const noResults = document.getElementById('noResults');
filter.addEventListener('input', () => {{
    const searchText = filter.value.trim().toLowerCase();
    let visibleRows = 0;
    rows.forEach(row => {{
        const matches = row.dataset.symbol.toLowerCase().includes(searchText);
        row.hidden = !matches;
        if (matches) visibleRows++;
    }});
    noResults.style.display = visibleRows ? 'none' : 'block';
}});
</script>
</body>
</html>"""


def main():
    columns, rows = get_stock_fundamentals()
    OUTPUT_FILE.write_text(build_html(columns, rows), encoding="utf-8")
    print(f"Created {OUTPUT_FILE} with {len(rows)} rows.")



main()
