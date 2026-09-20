# Update BTST_STOCK_EOD or BTST_STOCK_INTRADAY table to store BTST indicators
# Do run DAILY at 15:20

from datetime import datetime
import pandas as pd
import requests
import sys
sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")
import config
import Prepare_BTST_Indicators

import psycopg2
from psycopg2.extras import execute_values

DB_CONFIG = config.DB_CONFIG
def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def get_stock_candidates():
    query = f"""
        SELECT sem_trading_symbol as symbol, sem_smst_security_id as dhan_sec_id
        FROM DHAN_ID 
        --WHERE sem_instrument_name = 'NSE_EQ'
        order by symbol;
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
# End of get_stock_candidates()

CURRENT_TIME = datetime.now()
TIME900 = CURRENT_TIME.replace(hour=9, minute=0, second=00)
TIME1600 = CURRENT_TIME.replace(hour=16, minute=0, second=00)

UPDATED_AT = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
TODAY_DATE = datetime.now().strftime('%Y-%m-%d')

VOLUME_GAINERS_PAGE_URL = "https://www.nseindia.com/market-data/volume-gainers-spurts"
VOLUME_GAINERS_API_URL = (
    "https://www.nseindia.com/api/live-analysis-volume-gainers?index=SECURITIES_IN_FO"
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
}


def fetch_json(page_url: str, api_url: str) -> dict:
    """Request an NSE API after visiting the associated webpage for cookies."""
    with requests.Session() as session:
        session.headers.update(HEADERS)
        session.headers["Referer"] = page_url
        session.get(page_url, timeout=15)
        response = session.get(api_url, timeout=15)
        response.raise_for_status()
        return response.json()


def get_volume_gainers():
    """Get volume-gainers data from NSE."""
    result = fetch_json(VOLUME_GAINERS_PAGE_URL, VOLUME_GAINERS_API_URL)
    result_df = pd.DataFrame(result['data'])
    result_df.drop_duplicates(subset=['symbol'], keep='last', inplace=True)
    result_df_sorted=result_df.sort_values('symbol').reset_index(drop=True)
    result_dorkar = result_df_sorted[['symbol', 'ltp', 'pChange', 'week1AvgVolume', 'week1volChange', 'week2AvgVolume', 'week2volChange', 'volume', 'turnover']]

    return result_dorkar.to_dict(orient='records')


def gather_btst_data():
    stocks_df = get_stock_candidates()
    stocks_dict = stocks_df.set_index('symbol').to_dict(orient='index')
    # print(stocks_dict['SBIN']['dhan_sec_id'])
    volumers_df = get_volume_gainers()

    final_results = []

    for item in volumers_df:
        symbol = item['symbol']
        dhan_sec_id = stocks_dict.get(symbol, {}).get('dhan_sec_id')
        if dhan_sec_id is None:
            print(f"Symbol: {symbol} not found in the database.")
            continue
        print(f"Processing Symbol: {symbol}, Dhan Sec ID: {dhan_sec_id}")
        btst_indicators = Prepare_BTST_Indicators.btst("NSE_EQ", dhan_sec_id, symbol)

        if btst_indicators == {} :
            print(f"No BTST indicators for Symbol: {symbol}, Dhan Sec ID: {dhan_sec_id}")
            continue

        btst_indicators.update({
            "symbol": symbol,
            "dhan_sec_id": dhan_sec_id,
            "ltp": item['ltp'],
            "pChange": item['pChange'],
            "kobe": TODAY_DATE,
            "added_at": UPDATED_AT
        })
        final_results.append(btst_indicators)

    # Do something with the final_results: upsert into Postgres table BTST_STOCK
    update_table(final_results)
    print(f"Upserted {len(final_results)} records into BTST_STOCK")


def update_table(records):
    """Bulk insert/update records into BTST_STOCK table using execute_values.

    Assumes `dhan_sec_id` is the conflict target if present; otherwise uses
    the first column as the conflict key and performs DO NOTHING when no
    updatable columns exist.
    """
    if not records:
        print("No records to update.")
        return

    # Determine the full set of columns across all records
    cols = []
    seen = set()
    for r in records:
        for k in r.keys():
            if k not in seen:
                seen.add(k)
                cols.append(k)

    # Prepare rows in consistent column order
    rows = [[rec.get(c) for c in cols] for rec in records]

    columns_sql = ', '.join(cols)

    # Use composite primary key (symbol, kobe) for conflict handling if present
    pk_cols = ['symbol', 'kobe']
    if all(c in cols for c in pk_cols):
        conflict_cols = pk_cols
    else:
        # fallback to first column if composite key not present
        conflict_cols = [cols[0]]

    conflict_sql = '(' + ', '.join(conflict_cols) + ')'

    # Build update clause excluding the conflict target columns
    updatable = [c for c in cols if c not in conflict_cols]
    if updatable:
        update_assignments = ', '.join([f"{c} = EXCLUDED.{c}" for c in updatable])
        on_conflict = f"ON CONFLICT {conflict_sql} DO UPDATE SET {update_assignments}"
    else:
        on_conflict = f"ON CONFLICT {conflict_sql} DO NOTHING"

    conn = get_connection()
    tablename = "BTST_STOCK_EOD"

    if CURRENT_TIME <= TIME1600 or CURRENT_TIME >= TIME900:
        tablename = "BTST_STOCK_INTRADAY"
        sql_delete_table = f"DELETE FROM BTST_STOCK_INTRADAY;"
        try:
            cur = conn.cursor()
            cur.execute(sql_delete_table)
            conn.commit()
            print(f"Old data deleted from BTST_STOCK_INTRADAY")
        except Exception as e:
            print(f"Error deleting old data from BTST_STOCK_INTRADAY:", e)
            conn.rollback()
        finally:
            cur.close()

    insert_sql = f"INSERT INTO {tablename} ({columns_sql}) VALUES %s {on_conflict}"
    
    try:
        with conn.cursor() as cur:
            execute_values(cur, insert_sql, rows)
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Failed to upsert records: {e}")
        raise
    finally:
        conn.close()

gather_btst_data()