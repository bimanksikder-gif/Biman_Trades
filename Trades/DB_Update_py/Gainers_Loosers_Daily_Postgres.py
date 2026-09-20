"""Fetch NSE volume-gainers and top gainers/losers data as JSON.
Up/insert that data to Tables -  MOVERS_VOLUME_EOD and MOVERS_PRICE_EOD
If time is between 900 and 1600 then tablename - MOVERS_VOLUME_INTRADAY and MOVERS_PRICE_INTRADAY
Do execute this AFTER 1600, AT 9:08am, anytime during trading window  - EVERYDAY
Delete those tables time to time.
"""

# import json
from datetime import datetime
import pandas as pd
import requests
import psycopg2
from psycopg2.extras import execute_values
import sys

sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")

import config

DB_CONFIG = config.DB_CONFIG

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

CURRENT_TIME = datetime.now()
TIME900 = CURRENT_TIME.replace(hour=9, minute=0, second=00)
TIME1600 = CURRENT_TIME.replace(hour=16, minute=0, second=00)


VOLUME_GAINERS_PAGE_URL = "https://www.nseindia.com/market-data/volume-gainers-spurts"
VOLUME_GAINERS_API_URL = (
    "https://www.nseindia.com/api/live-analysis-volume-gainers?index=SECURITIES_IN_FO"
)
TOP_GAINERS_LOSERS_PAGE_URL = "https://www.nseindia.com/market-data/top-gainers-losers"
TOP_GAINERS_API_URL = (
    "https://www.nseindia.com/api/live-analysis-variations?index=gainers"
)
TOP_LOSERS_API_URL = (
    "https://www.nseindia.com/api/live-analysis-variations?index=loosers"   # not losers
)

INDEX_PERFORMANCE_PAGE_URL = "https://www.nseindia.com/market-data/live-market-indices"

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
    json_response = fetch_json(VOLUME_GAINERS_PAGE_URL, VOLUME_GAINERS_API_URL)
    dict_data = json_response['data'] if json_response is not None else []
    df = pd.DataFrame(dict_data)
    return df

# Gainers or Losers index - 'NIFTY', 'BANKNIFTY', 'NIFTYNEXT50', 'SecGtr20', 'SecLwr20', 'FOSec', 'allSec'
def get_top_gainers():
    """Get top gainers data from NSE."""
    data = fetch_json(TOP_GAINERS_LOSERS_PAGE_URL, TOP_GAINERS_API_URL)
    categories=['NIFTY', 'BANKNIFTY','NIFTYNEXT50','FOSec']   # 'SecGtr20','SecLwr20', ,'allSec'

    df=pd.concat([pd.DataFrame(data[cat]['data']) for cat in categories if cat in data])  # ['symbol','ltp']
    df.drop_duplicates(subset=['symbol'], keep='last', inplace=True)
    df_sorted=df.sort_values(by='perChange', ascending=False).reset_index(drop=True)
    # print(df_sorted.to_string(index=False))
   
    return df_sorted

def get_top_losers():
    """Get top losers data from NSE."""
    data = fetch_json(TOP_GAINERS_LOSERS_PAGE_URL, TOP_LOSERS_API_URL)
    categories=['NIFTY', 'BANKNIFTY','NIFTYNEXT50','FOSec']   # 'SecGtr20','SecLwr20', ,'allSec'

    df=pd.concat([pd.DataFrame(data[cat]['data']) for cat in categories if cat in data])  # ['symbol','ltp']
    df.drop_duplicates(subset=['symbol'], keep='last', inplace=True)
    df_sorted=df.sort_values(by='perChange', ascending=True).reset_index(drop=True)
    # print(df_sorted.to_string(index=False))
   
    return df_sorted


def upsert_movers_volume(rows:list) :
    conn = get_connection()
    cur = conn.cursor()
    
    tablename = "MOVERS_VOLUME_EOD"

    # sql_delete = f"DELETE FROM {tablename} WHERE updated_at < NOW() - INTERVAL '1 day';"

    if CURRENT_TIME <= TIME1600 or CURRENT_TIME >= TIME900:
        tablename = "MOVERS_VOLUME_INTRADAY"
        sql_delete_table = f"DELETE FROM MOVERS_VOLUME_INTRADAY;"
        try:
            cur.execute(sql_delete_table)
            conn.commit()
            print(f"Old data deleted from MOVERS_VOLUME_INTRADAY")
        except Exception as e:
            print(f"Error deleting old data from MOVERS_VOLUME_INTRADAY:", e)
            conn.rollback()

    
    sql = f"""
    INSERT INTO {tablename}(
        symbol, companyName, volume, week1AvgVolume, week1volChange,
        week2AvgVolume, week2volChange, ltp, pChange, turnover, updated_at
    )
    VALUES %s
    ON CONFLICT(symbol)
    DO UPDATE SET
        symbol=EXCLUDED.symbol, 
        companyName=EXCLUDED.companyName, 
        volume=EXCLUDED.volume, 
        week1AvgVolume=EXCLUDED.week1AvgVolume, 
        week1volChange=EXCLUDED.week1volChange, 
        week2AvgVolume=EXCLUDED.week2AvgVolume, 
        week2volChange=EXCLUDED.week2volChange, 
        ltp=EXCLUDED.ltp, 
        pChange=EXCLUDED.pChange, 
        turnover=EXCLUDED.turnover, 
        updated_at=EXCLUDED.updated_at
    """

    values = [ tuple((list(r)) + [datetime.now()]) for r in rows ]

    try: 
        execute_values(cur, sql, values)
    except Exception as e:
        print("Error inserting data:", e)
        conn.rollback()

    conn.commit()
    cur.close()
    conn.close()

    print(f"Data Inserted successfully into {tablename}")
#End of upsert_movers_volume()


def upsert_movers_price(rows:list) :
    conn = get_connection()
    cur = conn.cursor()

    tablename = "MOVERS_PRICE_EOD"

    if CURRENT_TIME <= TIME1600 or CURRENT_TIME >= TIME900:
        tablename = "MOVERS_PRICE_INTRADAY"
        sql_delete_table = f"DELETE FROM MOVERS_PRICE_INTRADAY;"
        try:
            cur.execute(sql_delete_table)
            conn.commit()
            print(f"Old data deleted from MOVERS_PRICE_INTRADAY")
        except Exception as e:
            print(f"Error deleting old data from MOVERS_PRICE_INTRADAY:", e)
            conn.rollback()


    sql = f"""
    INSERT INTO {tablename}(
        symbol, series, open_price, high_price, low_price, ltp,
        prev_price, net_price, trade_quantity, turnover, market_type,
        ca_ex_dt, ca_purpose, perChange, updated_at
    )
    VALUES %s
    ON CONFLICT(symbol)
    DO UPDATE SET
        symbol=EXCLUDED.symbol,
        series=EXCLUDED.series,
        open_price=EXCLUDED.open_price,
        high_price=EXCLUDED.high_price,
        low_price=EXCLUDED.low_price,
        ltp=EXCLUDED.ltp,
        prev_price=EXCLUDED.prev_price,
        net_price=EXCLUDED.net_price,
        trade_quantity=EXCLUDED.trade_quantity,
        turnover=EXCLUDED.turnover,
        market_type=EXCLUDED.market_type,
        ca_ex_dt=EXCLUDED.ca_ex_dt,
        ca_purpose=EXCLUDED.ca_purpose,
        perChange=EXCLUDED.perChange,
        updated_at=EXCLUDED.updated_at
    """

    values = [ tuple((list(r)) + [datetime.now()]) for r in rows ]

    try: 
        execute_values(cur, sql, values)
    except Exception as e:
        print("Error inserting data:", e)
        conn.rollback()

    conn.commit()
    cur.close()
    conn.close()

    print(f"Data Inserted successfully into {tablename}")
#End of upsert_movers_price()


def main():
    # data = {
    #     # "volume_gainers": get_volume_gainers(),
    #     # "top_gainers_losers": get_top_gainers_losers(),
    # }
    # print(json.dumps(data, indent=2))

    vol_gainers_df = get_volume_gainers()
    vol_value_lists = vol_gainers_df.values.tolist()

    gainers_df = pd.DataFrame(get_top_gainers())
    losers_df = pd.DataFrame(get_top_losers())

    price_df = pd.concat([gainers_df[0:15], losers_df[0:15]], ignore_index=True)
    price_value_lists = price_df.values.tolist()

    upsert_movers_volume(vol_value_lists)
    upsert_movers_price(price_value_lists)


main()
