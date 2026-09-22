"""Create the Stock Character HTML report from PostgreSQL data."""

from datetime import date, datetime
from html import escape
from pathlib import Path
import sys

sys.path.append(r"d:\Trade\Algo-Trade\Django-app\trade_venv1\Biman_Trades\Trades\py-codes")
import config

import psycopg2


DB_CONFIG = config.DB_CONFIG
OUTPUT_FILE = Path(r"D:\Trade\Algo-Trade\Django-app\trade_venv1\Biman_Trades\Trades\templates\Stock_Character.html")


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_stock_character_data():
    """Read every stock character row, sorted by symbol and trend."""
    query = "SELECT * FROM stock_character ORDER BY symbol, trend"
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            columns = [column.name for column in cursor.description]
            rows = cursor.fetchall()
    return columns, rows


def display_value(value):
    if value is None:
        return ""
    if isinstance(value, (date, datetime)):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    return str(value)


def build_html(columns, rows):
    symbol_index = columns.index("symbol")
    headers = "".join(f"<th>{escape(column.replace('_', ' '))}</th>" for column in columns)
    table_rows = []

    for row in rows:
        symbol = escape(display_value(row[symbol_index]), quote=True)
        cells = "".join(f"<td>{escape(display_value(value))}</td>" for value in row)
        table_rows.append(f'<tr data-symbol="{symbol}">{cells}</tr>')

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stock Character</title>
<style>
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: #f3f7fb; color: #1f2937; font-family: Arial, sans-serif; }}
    .page {{ max-width: 1600px; margin: auto; padding: 24px; }}
    h1 {{ margin: 0 0 18px; color: #143b66; }}
    #symbolFilter {{ width: min(360px, 100%); padding: 11px 14px; border: 1px solid #b9c7d8; border-radius: 7px; font-size: 15px; }}
    .table-wrap {{ max-height: calc(100vh - 145px); margin-top: 18px; overflow: auto; background: #fff; border: 1px solid #d7e1ec; border-radius: 8px; }}
    table {{ width: 100%; border-collapse: collapse; white-space: nowrap; }}
    th, td {{ padding: 11px 14px; text-align: left; border-bottom: 1px solid #e6ebf1; }}
    th {{ position: sticky; top: 0; z-index: 1; background: #143b66; color: #fff; text-transform: capitalize; }}
    tbody tr:nth-child(even) {{ background: #f8fbff; }}
    tbody tr:hover {{ background: #e6f1ff; }}
    #noResults {{ display: none; padding: 20px; color: #64748b; }}
</style>
</head>
<body>
<main class="page">
    <h1>Stock Character</h1>
    <input id="symbolFilter" type="search" placeholder="Filter by symbol..." autofocus>
    <div class="table-wrap">
        <table>
            <thead><tr>{headers}</tr></thead>
            <tbody>{''.join(table_rows)}</tbody>
        </table>
        <div id="noResults">No matching symbols found.</div>
    </div>
</main>
<script>
const filter = document.getElementById('symbolFilter');
const rows = [...document.querySelectorAll('tbody tr')];
const noResults = document.getElementById('noResults');
filter.addEventListener('input', () => {{
    const text = filter.value.trim().toLowerCase();
    let visible = 0;
    rows.forEach(row => {{
        const matches = row.dataset.symbol.toLowerCase().includes(text);
        row.hidden = !matches;
        if (matches) visible++;
    }});
    noResults.style.display = visible ? 'none' : 'block';
}});
</script>
</body>
</html>"""


def main():
    columns, rows = get_stock_character_data()
    OUTPUT_FILE.write_text(build_html(columns, rows), encoding="utf-8")
    print(f"Created {OUTPUT_FILE} with {len(rows)} rows.")


if __name__ == "__main__":
    main()
