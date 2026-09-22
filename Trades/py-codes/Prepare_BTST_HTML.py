from datetime import datetime
import re
import os
import sys
import psycopg2
import html

# ensure project py-codes on path to import config
sys.path.append(os.path.dirname(os.path.dirname(__file__)) + "\\py-codes")
import config

DB_CONFIG = config.DB_CONFIG
OUTPUT_HTML = r"D:\Trade\Algo-Trade\Django-app\trade_venv1\Biman_Trades\Trades\templates\BTST_Latest.html"

WORD_GREEN = re.compile(r"\b(?:up|above|double)\b", re.IGNORECASE)
WORD_RED = re.compile(r"\b(?:down|below|low)\b", re.IGNORECASE)


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def fetch_latest_rows():
    """Return (latest_date, columns, rows) for records where DATE(added_at)=latest_date."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT DATE(MAX(added_at)) FROM BTST_STOCK")
            latest = cur.fetchone()[0]
            if latest is None:
                return None, [], []

            cur.execute("SELECT * FROM BTST_STOCK WHERE DATE(added_at) = %s ORDER BY symbol", (latest,))
            rows = cur.fetchall()
            cols = [desc[0] for desc in cur.description]
            return latest, cols, rows
    finally:
        conn.close()


def highlight_text(s):
    if s is None:
        return ''
    text = str(s)
    # escape HTML
    text = html.escape(text)
    # highlight words using function-based replacements to avoid backreference issues
    text = WORD_GREEN.sub(lambda m: f"<span class=\"green bold\">{m.group(0)}</span>", text)
    text = WORD_RED.sub(lambda m: f"<span class=\"red\">{m.group(0)}</span>", text)
    return text


def highlight_rsi(val):
    try:
        r = float(val)
    except Exception:
        return html.escape(str(val))
    if r < 35:
        return f"<span class=\"red bold\">{r}</span>"
    # interpret as green when between 60 and 80 inclusive
    if 60 <= r <= 80:
        return f"<span class=\"green bold\">{r}</span>"
    return str(r)


def find_columns(cols):
    cols_lower = [c.lower() for c in cols]
    cols_15 = [c for c in cols if re.search(r"15|15m|_15|15_min|m15", c.lower())]
    cols_1d = [c for c in cols if re.search(r"\b1d\b|day|daily|_1d|d1|1_day", c.lower())]
    # fallback heuristics
    if not cols_15:
        # try rsi fields that contain '15'
        cols_15 = [c for c in cols if 'rsi' in c.lower() and '15' in c.lower()]
    if not cols_1d:
        cols_1d = [c for c in cols if 'rsi' in c.lower() and ('1d' in c.lower() or 'day' in c.lower())]
    # final fallback: use any rsi fields for 15 and 1d
    if not cols_15:
        cols_15 = [c for c in cols if 'rsi' in c.lower()][:1]
    if not cols_1d:
        cols_1d = [c for c in cols if 'rsi' in c.lower()][-1:]
    return cols_15, cols_1d


def build_html(latest, cols, rows):
    cols_15, cols_1d = find_columns(cols)

    css = '''
    <style>
    body{font-family: Arial, Helvetica, sans-serif; margin:0; padding:0;}
    .table-wrap{padding:24px; max-width:1200px; margin:18px auto}
    .card{background:#fff; border-radius:8px; box-shadow:0 6px 18px rgba(0,0,0,0.06); overflow:hidden}
    table{border-collapse:collapse; width:100%;}
    thead th{position:sticky; top:0; background:linear-gradient(90deg,#0f1724,#0b3a2e); color:#fff; padding:14px 16px; text-align:left; font-size:15px}
    tbody td{padding:12px 16px; border-bottom:1px solid #f1f3f5; vertical-align:top}
    tr:hover{background:linear-gradient(90deg, rgba(15,23,36,0.02), rgba(11,58,46,0.01))}
    .symbol{width:260px; font-weight:700; font-size:15px}
    .symbol-name{display:block; font-weight:800; font-size:16px; color:#111}
    .meta-values{margin-top:6px; font-size:13px; color:#555}
    .ltp{margin-right:10px; color:#222}
    .pchange{padding:2px 8px; border-radius:12px; font-weight:700}
    .pchange.pos{background:#e6f4ea; color:#116530}
    .pchange.neg{background:#fff1f0; color:#8b1f1f}
    .green{color:#0b7a3e}
    .red{color:#c00}
    .bold{font-weight:700}
    .mini{font-size:13px; color:#333}
    .meta{margin:14px 20px; color:#333}
    </style>
    '''

    header = f"<div class=\"meta\">Report date: <strong>{latest}</strong> — generated: {datetime.now()}</div>"

    rows_html = []
    for row in rows:
        row_map = dict(zip(cols, row))
        symbol = html.escape(str(row_map.get('symbol', '')))
        # build ltp and pChange display under symbol
        ltp_val = row_map.get('ltp', row_map.get('lt_price', None))
        pchange_val = row_map.get('pChange', row_map.get('pchange', None))
        # format pchange with sign class
        pchange_html = ''
        if pchange_val is not None:
            try:
                pnum = float(pchange_val)
                cls = 'pos' if pnum >= 0 else 'neg'
                pchange_html = f"<span class=\"pchange {cls}\">{pnum:+.2f}%</span>"
            except Exception:
                pchange_html = f"<span class=\"pchange\">{html.escape(str(pchange_val))}</span>"
        ltp_html = f"<span class=\"ltp\">LTP: {highlight_text(ltp_val)}</span>" if ltp_val is not None else ''
        symbol_html = f"<div class=\"symbol\"><span class=\"symbol-name\">{symbol}</span><div class=\"meta-values\">{ltp_html}{pchange_html}</div></div>"

        # 15min cell
        parts_15 = []
        for c in cols_15:
            val = row_map.get(c)
            if val is None:
                continue
            if 'rsi' in c.lower():
                parts_15.append(f"{c}: {highlight_rsi(val)}")
            else:
                parts_15.append(f"{c}: {highlight_text(val)}")
        cell_15 = '<br>'.join(parts_15) if parts_15 else '&nbsp;'

        # 1d cell
        parts_1d = []
        for c in cols_1d:
            val = row_map.get(c)
            if val is None:
                continue
            if 'rsi' in c.lower():
                parts_1d.append(f"{c}: {highlight_rsi(val)}")
            else:
                parts_1d.append(f"{c}: {highlight_text(val)}")
        cell_1d = '<br>'.join(parts_1d) if parts_1d else '&nbsp;'

        rows_html.append(f"<tr><td>{symbol_html}</td><td class=\"mini\">{cell_15}</td><td class=\"mini\">{cell_1d}</td></tr>")

    html_doc = f"<html><head><meta charset=\"utf-8\"><title>BTST Latest {latest}</title>{css}</head><body><div class=\"table-wrap\">{header}<table><thead><tr><th>Symbol</th><th>15 min data</th><th>1d data</th></tr></thead><tbody>" + '\n'.join(rows_html) + "</tbody></table></div></body></html>"
    return html_doc


def save_html(content, path=OUTPUT_HTML):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Saved HTML to {path}")


def main():
    latest, cols, rows = fetch_latest_rows()
    if latest is None or not rows:
        print("No data found in BTST_STOCK.")
        return
    html_content = build_html(latest, cols, rows)
    save_html(html_content)


main()
