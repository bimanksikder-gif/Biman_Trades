'''
To find out how any stock's open=high or open=low
Display their success rate from OPEN_EQ_HIGH_LOW_90D table and that day change percentage.
Thus this will suggest stocks for intraday trading based on their open high low prices.
** open high low prices gap has tolerrance of 0.14% for the comparison.
'''

from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd
import requests
import psycopg2
# from psycopg2.extras import execute_values
import sys

sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")

import config

DB_CONFIG = config.DB_CONFIG

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def get_symbols():
    query1 = f"""
        SELECT symbol, dhan_sec_id, market_cap, price, within_1030_success_count, within_1030_fail_count
        FROM OPEN_EQ_HIGH_LOW_90D
        WHERE market_cap > 200000000000
	        and within_1030_success_count > within_1030_fail_count
    """

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query1)
            columns = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
        return pd.DataFrame(rows, columns=columns)
    finally:
        conn.close()
# End of get_symbols()

DHAN_CLIENT_ID = config.Biman.DHAN_CLIENT_ID
DHAN_ACCESS_TOKEN = config.Biman.DHAN_ACCESS_TOKEN

def collect_daily_data(security_id="7358"):   # SBIN=3045, DATAPATTNS=7358
    file_path = Path("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes\\config.py")
    epoch_time = file_path.stat().st_mtime
    file_time = datetime.fromtimestamp(epoch_time)
    to_date = datetime.today()
    if (to_date - file_time).days > 0 :
        print("Access token is expired. Please update the access token in config.py")
        exit()

    from_date = to_date - timedelta(days=3)

    url = "https://api.dhan.co/v2/charts/intraday"

    payload = {
        "securityId": security_id,
        "exchangeSegment": 'NSE_EQ',
        "instrument": 'EQUITY',
        "interval": "5",
        "oi": True,
        "fromDate": from_date.strftime("%Y-%m-%d"),   # to_date,
        "toDate": to_date.strftime("%Y-%m-%d")
    }

    headers = {
        "access-token": DHAN_ACCESS_TOKEN,
        "client-id": DHAN_CLIENT_ID,
        "Content-Type": "application/json"
    }

    try :
        r = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=60
        )
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        print(f"Error occurred while fetching data for security ID: {security_id}. Error: {e}")
        return None

    if "open" not in data:
        return None

    df = pd.DataFrame({
        "date": pd.to_datetime(data["timestamp"], unit="s", utc=True).tz_convert('Asia/Kolkata'),
        "open": data["open"],
        "high": data["high"],
        "low": data["low"],
        "close": data["close"],
        "volume": data["volume"]
    })

    df.sort_values("date", inplace=True)

    return df
# End of collect_daily_data(security_id="3045")   # SBIN


def prepare_itraday_stock_list():
    stocks = get_symbols()
    buy_tuple_list = []
    sell_tuple_list = []
    
    for _, stock_row in stocks.iterrows():
        symbol = stock_row['symbol']
        dhan_sec_id = stock_row['dhan_sec_id']
        market_cap = stock_row['market_cap']
        price = round(stock_row['price'], 2)
        success_count = stock_row['within_1030_success_count']
        fail_count = stock_row['within_1030_fail_count']
        
        df = collect_daily_data(security_id=dhan_sec_id)
        if df is None or df.empty:
            print(f"No data found for symbol: {symbol}, security ID: {dhan_sec_id}")
            continue

        open = df['open'].iloc[-1]
        high = df['high'].iloc[-1]
        low = df['low'].iloc[-1]
        close = df['close'].iloc[-1]
        # volume = df['volume'].iloc[-1]

        o_h_perc = round((high - open)/open * 100, 2)
        o_l_perc = round((open - low)/open * 100, 2)

        if o_h_perc > 0.14 and o_l_perc > 0.14:
            continue

        if close > open and o_l_perc <= 0.14:
            success_rate = success_count / (success_count + fail_count) * 100
            today_change_perc = round((close - open)/open * 100,2)
            buy_tuple_list.append((symbol, "BUY", success_rate, float(o_l_perc), float(today_change_perc), market_cap, float(price)))
            print(f"BUY : {symbol}")

        if close < open and o_h_perc <= 0.14:
            success_rate = success_count / (success_count + fail_count) * 100
            today_change_perc = round((close - open)/open * 100,2)
            sell_tuple_list.append((symbol, "SELL", success_rate, float(o_h_perc), float(today_change_perc), market_cap, float(price)))
            print(f"SELL : {symbol}")

    # print("Buy : ", buy_tuple_list)
    # print("Sell : ",sell_tuple_list)
    return buy_tuple_list, sell_tuple_list

if __name__ == "__main__":
    prepare_itraday_stock_list()