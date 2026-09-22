'''
This is being prepared from mainly stock_longterm table. So, this data is not stored into another table.
Execute this file and open below HTML file to check data.
D:/Trade/Algo-Trade/Django-app/trade_venv1/Biman_Trades/Trades/html/GFS_Postgres_report.html
'''

#import os
import sys
from datetime import datetime, timedelta
import html
#import time
from pathlib import Path
#from turtle import color
import pandas as pd
import psycopg2
import requests
import sys

sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")

import config

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

# print(sys.path)
# exit()

DB_CONFIG = config.DB_CONFIG
CLIENT_ID = config.Biman.DHAN_CLIENT_ID
ACCESS_TOKEN = config.Biman.DHAN_ACCESS_TOKEN

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_HTML = PROJECT_ROOT / "templates" / "GFS_Postgres_report.html"
# D:\Trade\Algo-Trade\Django-app\trade_venv1\Biman_Trades\Trades\html\GFS_Postgres_report.html
REPORT_COLUMNS = [
    "symbol",
    "monthly_rsi_14",
    "weekly_rsi_14",
    "daily_rsi_14",
    "weekly_atr",
    "monthly_atr",
    "weekly_volume",
    "last_price",
    "daily_volume_7d",
    "daily_volume_ema_14",
]


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_candidate_rows():
    query = """
        SELECT
            sl.symbol,
            sl.monthly_rsi_14,
            sl.weekly_rsi_14,
            sl.daily_rsi_14,
            sl.weekly_atr,
            sl.monthly_atr,
            sl.weekly_volume,
            s.dhan_sec_id
        FROM stock_longterm sl
        LEFT JOIN symbols s ON s.symbol = sl.symbol
        WHERE sl.monthly_rsi_14 IS NOT NULL
          AND sl.weekly_rsi_14 IS NOT NULL
          AND sl.monthly_rsi_14 > 60
          AND sl.weekly_rsi_14 > 60
          AND sl.daily_rsi_14 < 65
        ORDER BY sl.monthly_rsi_14 DESC, sl.weekly_rsi_14 DESC, sl.symbol
    """

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query)
            columns = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
        return pd.DataFrame(rows, columns=columns)
    finally:
        conn.close()


def fetch_daily_price_and_volume(security_id):
    if not security_id:
        return None, None, None

    from_date = (datetime.now() - timedelta(days=25)).strftime("%Y-%m-%d")
    to_date = datetime.now().strftime("%Y-%m-%d")

    payload = {
        "securityId": str(security_id),
        "exchangeSegment": "NSE_EQ",
        "instrument": "EQUITY",
        "expiryCode": 0,
        "oi": False,
        "fromDate": from_date,
        "toDate": to_date,
    }

    headers = {
        "access-token": ACCESS_TOKEN,
        "client-id": CLIENT_ID,
        "Content-Type": "application/json",
    }

    for attempt in range(3):
        try:
            response = requests.post(
                "https://api.dhan.co/v2/charts/historical",
                json=payload,
                headers=headers,
                timeout=0.6,
            )
            response_text = response.text.lower()
            if response.status_code == 429 or "rate limit" in response_text or "rate-limit" in response_text:
                if attempt < 2:
                    # time.sleep(0.08)
                    continue
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as exc:
            error_text = str(exc).lower()
            if (attempt < 2) and ("rate limit" in error_text or "429" in error_text):
                # time.sleep(0.08)
                continue
            return None, None, None
        except Exception:
            return None, None, None

        if not data or "volume" not in data or not data.get("volume"):
            return None, None, None

        closes = pd.Series(data.get("close", []), dtype=float)
        volumes = pd.Series(data["volume"], dtype=float)

        last_price = round(float(closes.iloc[-1]), 2) if len(closes) else None

        if len(volumes) >= 7:
            last_7_day_volume = round(float(volumes.tail(7).mean()), 2)
        else:
            last_7_day_volume = round(float(volumes.iloc[-1]), 2) if len(volumes) else None

        if len(volumes) >= 14:
            ema_14 = round(float(volumes.ewm(span=14, adjust=False).mean().iloc[-1]), 2)
        elif len(volumes) >= 1:
            ema_14 = round(float(volumes.iloc[-1]), 2)
        else:
            ema_14 = None

        return last_price, last_7_day_volume, ema_14

    return None, None, None


def build_report_rows():
    df = get_candidate_rows()
    rows = []

    for _, row in df.iterrows():
        last_price, daily_volume, daily_volume_ema_14 = fetch_daily_price_and_volume(row.get("dhan_sec_id"))

        if daily_volume is None and pd.notna(row.get("weekly_volume")):
            daily_volume = round(float(row.get("weekly_volume", 0)) / 7, 2)

        if daily_volume_ema_14 is None and daily_volume is not None:
            daily_volume_ema_14 = daily_volume

        rows.append(
            {
                "symbol": row.get("symbol"),
                "monthly_rsi_14": round(float(row.get("monthly_rsi_14")), 2) if pd.notna(row.get("monthly_rsi_14")) else None,
                "weekly_rsi_14": round(float(row.get("weekly_rsi_14")), 2) if pd.notna(row.get("weekly_rsi_14")) else None,
                "daily_rsi_14": round(float(row.get("daily_rsi_14")), 2) if pd.notna(row.get("daily_rsi_14")) else None,
                "weekly_atr": round(float(row.get("weekly_atr")), 2) if pd.notna(row.get("weekly_atr")) else None,
                "monthly_atr": round(float(row.get("monthly_atr")), 2) if pd.notna(row.get("monthly_atr")) else None,
                "weekly_volume": round(float(row.get("weekly_volume")), 2) if pd.notna(row.get("weekly_volume")) else None,
                "last_price": last_price,
                "daily_volume_7d": daily_volume,
                "daily_volume_ema_14": daily_volume_ema_14,
            }
        )
        print(f"Processed symbol: {row.get('symbol')}, last_price: {last_price}")

    return rows


def build_report_html(rows, source_path=None):
    source_path_text = html.escape(str(source_path or Path(__file__).resolve()))
    filter_row = "".join(
        f"<th><input class=\"filter-box\" type=\"text\" placeholder=\"Filter, >60, <0.3, 40-60\" onkeyup=\"filterTable()\"></th>"
        for _ in REPORT_COLUMNS
    )
    header_row = "".join(
        f"<th onclick=\"sortTable({index})\">{html.escape(column)}</th>"
        for index, column in enumerate(REPORT_COLUMNS)
    )

    body_rows = []
    for row in rows:
        cells = []
        for column in REPORT_COLUMNS:
            value = row.get(column)
            if value is None:
                display_value = ""
            else:
                display_value = str(value)
            cells.append(f"<td>{html.escape(display_value)}</td>")
        body_rows.append("<tr>" + "".join(cells) + "</tr>")

    table_body = "".join(body_rows)

    return f"""<!DOCTYPE html>
<html lang=\"en\">
<head>
    <meta charset=\"utf-8\">
    <title>GFS Postgres Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 24px; }}
        table {{ border-collapse: collapse; width: 100%; font-size: 12px; }}
        th, td {{ border: 1px solid #ccc; padding: 8px; text-align: left; }}
        thead th {{
            background-color: #f2f2f2;
            cursor: pointer;
            position: sticky;
            z-index: 20;
            box-shadow: 0 1px 0 #ccc;
        }}
        thead tr:first-child th {{ top: 0; }}
        thead tr:nth-child(2) th {{ top: 44px; }}
        tr:nth-child(even) {{ background-color: #fafafa; }}
        .filter-box {{ width: 95%; box-sizing: border-box; padding: 4px; }}
        .source-path {{ margin-bottom: 12px; font-size: 12px; color: #555; word-break: break-all; }}
    </style>
</head>
<body>
    <h1>GFS Postgres Report</h1>
    <div class="source-path"><strong>Source file:</strong> {source_path_text}</div>
    <table id=\"reportTable\">
        <thead>
            <tr>{filter_row}</tr>
            <tr>{header_row}</tr>
        </thead>
        <tbody>
            {table_body}
        </tbody>
    </table>
    <script>
    function sortTable(n) {{
        let table = document.getElementById(\"reportTable\");
        let switching = true;
        let dir = \"asc\";
        while (switching) {{
            switching = false;
            let rows = table.rows;
            for (let i = 2; i < rows.length - 1; i++) {{
                let shouldSwitch = false;
                let x = rows[i].getElementsByTagName(\"TD\")[n];
                let y = rows[i + 1].getElementsByTagName(\"TD\")[n];
                if (!x || !y) continue;
                let xv = x.innerText.toLowerCase();
                let yv = y.innerText.toLowerCase();
                let xn = parseFloat(xv);
                let yn = parseFloat(yv);
                if (!isNaN(xn) && !isNaN(yn)) {{
                    xv = xn;
                    yv = yn;
                }}
                if (dir === \"asc\") {{
                    if (xv > yv) {{
                        shouldSwitch = true;
                        break;
                    }}
                }} else {{
                    if (xv < yv) {{
                        shouldSwitch = true;
                        break;
                    }}
                }}
            }}
            if (shouldSwitch) {{
                rows[i].parentNode.insertBefore(rows[i + 1], rows[i]);
                switching = true;
            }} else if (dir === \"asc\") {{
                dir = \"desc\";
                switching = true;
            }}
        }}
    }}

    function parseNumericValue(value) {{
        if (!value) return null;
        const cleaned = String(value).replace(/[,\\s%$]/g, "").trim();
        const numeric = parseFloat(cleaned);
        return Number.isFinite(numeric) ? numeric : null;
    }}

    function matchesFilter(cellText, term) {{
        const filterTerm = String(term || \"\").trim();
        if (!filterTerm) return true;

        const numericValue = parseNumericValue(cellText);
        if (numericValue === null) {{
            return String(cellText).toUpperCase().includes(filterTerm.toUpperCase());
        }}

        const rangeMatch = filterTerm.match(/^(-?\\d+(?:\\.\\d+)?)\\s*-\\s*(-?\\d+(?:\\.\\d+)?)$/);
        if (rangeMatch) {{
            const lower = parseFloat(rangeMatch[1]);
            const upper = parseFloat(rangeMatch[2]);
            return numericValue >= Math.min(lower, upper) && numericValue <= Math.max(lower, upper);
        }}

        const operatorMatch = filterTerm.match(/^(>=|<=|>|<)\\s*(-?\\d+(?:\\.\\d+)?)$/);
        if (operatorMatch) {{
            const operator = operatorMatch[1];
            const limit = parseFloat(operatorMatch[2]);
            if (operator === \">=\") return numericValue >= limit;
            if (operator === \"<=\") return numericValue <= limit;
            if (operator === \">\") return numericValue > limit;
            if (operator === \"<\") return numericValue < limit;
        }}

        const exactMatch = parseNumericValue(filterTerm);
        if (exactMatch !== null) {{
            return numericValue === exactMatch;
        }}

        return String(cellText).toUpperCase().includes(filterTerm.toUpperCase());
    }}

    function filterTable() {{
        let table = document.getElementById(\"reportTable\");
        let filters = document.getElementsByClassName(\"filter-box\");
        let rows = table.getElementsByTagName(\"tr\");
        for (let i = 2; i < rows.length; i++) {{
            let visible = true;
            for (let j = 0; j < filters.length; j++) {{
                let filter = filters[j].value.trim();
                if (!filter) continue;
                let td = rows[i].getElementsByTagName(\"td\")[j];
                if (!td) {{
                    visible = false;
                    break;
                }}
                if (!matchesFilter(td.innerText, filter)) {{
                    visible = false;
                    break;
                }}
            }}
            rows[i].style.display = visible ? \"\" : \"none\";
        }}
    }}
    </script>
</body>
</html>
"""

def write_report(output_path=OUTPUT_HTML):
    rows = build_report_rows()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(build_report_html(rows, Path(__file__).resolve()), encoding="utf-8")
    print(f"Wrote {len(rows)} matching rows to {output_path}")
    return rows


if __name__ == "__main__":
    write_report()
