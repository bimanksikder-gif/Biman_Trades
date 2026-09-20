'''
To find out how any stock perform on the day when open_price=high_price or open_price=low_price
How much move does it offer on those dates.
Update postgre table with the data.
We can find out the stocks which are performing well on those days and can be used for intraday trading.
Also, what are the latest most active stocks.
** open high low prices gap has tolerrance of 0.05% for the comparison.
'''

from datetime import datetime, timedelta
from pathlib import Path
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

def get_symbols():
    query1 = f"""
        SELECT symbol, dhan_sec_id, market_cap
        FROM stock_fundamentals
        WHERE market_cap>50000000000     -- and symbol like 'AV%'
        ORDER BY symbol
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

    from_date = to_date - timedelta(days=365)

    url = "https://api.dhan.co/v2/charts/historical"

    payload = {
        "securityId": str(security_id),
        "exchangeSegment": "NSE_EQ",
        "instrument": "EQUITY",
        "expiryCode": 0,
        "oi": False,
        "fromDate": from_date.strftime("%Y-%m-%d"),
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
        "date": pd.to_datetime(data["timestamp"], unit="s"),
        "open": data["open"],
        "high": data["high"],
        "low": data["low"],
        "close": data["close"],
        "volume": data["volume"]
    })

    df.sort_values("date", inplace=True)

    return df
# End of collect_daily_data(security_id="3045")   # SBIN

def prepare_symbol_counts():
    stocks = get_symbols()
    tuple_list = []

    for index1, stock_row in stocks.iterrows():
        symbol = stock_row['symbol']
        dhan_sec_id = stock_row['dhan_sec_id']
        market_cap = stock_row['market_cap']
        
        df = collect_daily_data(security_id=dhan_sec_id)
        if df is None:
            print(f"No data found for symbol: {symbol}, security ID: {dhan_sec_id}")
            continue

        open_high_count = 0
        open_high_2perc_count = 0
        open_low_count = 0
        open_low_2perc_count = 0

        open_high_tolerrance_count = 0
        open_high_tolerrance_2perc_count = 0
        open_low_tolerrance_count = 0
        open_low_tolerrance_2perc_count = 0

        print(f"Preparing : {symbol}")

        for index, row in df.iterrows():
            open_price = row['open']
            high_price = row['high']
            low_price = row['low']
            # close_price = row['close']
            # volume = row['volume']
            # kobe = row['date']

            # if open_price == high_price or open_price == low_price :
            #     print(f"{open_price}, {high_price}, {low_price} :  {kobe}")
            # continue

            if open_price == high_price:
                open_high_count += 1
                if low_price <= 0.96 * open_price:
                    open_high_2perc_count += 1
            elif open_price == low_price:
                open_low_count += 1
                if high_price >= 1.04 * open_price:
                    open_low_2perc_count += 1
            elif abs(open_price - high_price) <= 0.0014 * open_price:
                open_high_tolerrance_count += 1
                if low_price <= 0.96 * open_price:
                    open_high_tolerrance_2perc_count += 1
            elif abs(open_price - low_price) <= 0.0014 * open_price:
                open_low_tolerrance_count += 1
                if high_price >= 1.04 * open_price:
                    open_low_tolerrance_2perc_count += 1
            else:
                continue

        o_eq_h_failed = open_high_count - open_high_2perc_count
        o_eq_l_failed = open_low_count - open_low_2perc_count
        o_eq_h_tolerrance_failed = open_high_tolerrance_count - open_high_tolerrance_2perc_count
        o_eq_l_tolerrance_failed = open_low_tolerrance_count - open_low_tolerrance_2perc_count
        price = float(df.iloc[-1]['close'])

        tuple_list.append((
            symbol,
            dhan_sec_id,
            market_cap,
            price,
            open_high_count,
            open_high_2perc_count,
            o_eq_h_failed,
            open_low_count,
            open_low_2perc_count,
            o_eq_l_failed,
            open_high_tolerrance_count,
            open_high_tolerrance_2perc_count,
            o_eq_h_tolerrance_failed,
            open_low_tolerrance_count,
            open_low_tolerrance_2perc_count,
            o_eq_l_tolerrance_failed
        ))
        # print(f"{symbol} Exact : {open_high_count}, {open_high_2perc_count}")
        # print(f"{symbol} Tolerrance : {open_high_tolerrance_count}, {open_high_tolerrance_2perc_count}")

    return tuple_list


def update_open_eq_high_low():
    rows = prepare_symbol_counts()

    conn = get_connection()
    cur = conn.cursor()

    sql = """
    INSERT INTO OPEN_EQ_HIGH_LOW_HISTORY(
        symbol,
        dhan_sec_id,
        market_cap,
        price,
        open_high_count,
        open_high_2perc_count,
        o_eq_h_failed,
        open_low_count,
        open_low_2perc_count,
        o_eq_l_failed,
        open_high_tolerrance_count,
        open_high_tolerrance_2perc_count,
        o_eq_h_tolerrance_failed,
        open_low_tolerrance_count,
        open_low_tolerrance_2perc_count,
        o_eq_l_tolerrance_failed
    )
    VALUES %s
    ON CONFLICT(symbol)
    DO UPDATE SET
        symbol=EXCLUDED.symbol,
        dhan_sec_id=EXCLUDED.dhan_sec_id,
        market_cap=EXCLUDED.market_cap,
        price=EXCLUDED.price,
        open_high_count=EXCLUDED.open_high_count,
        open_high_2perc_count=EXCLUDED.open_high_2perc_count,
        o_eq_h_failed=EXCLUDED.o_eq_h_failed,
        open_low_count=EXCLUDED.open_low_count,
        open_low_2perc_count=EXCLUDED.open_low_2perc_count,
        o_eq_l_failed=EXCLUDED.o_eq_l_failed,
        open_high_tolerrance_count=EXCLUDED.open_high_tolerrance_count,
        open_high_tolerrance_2perc_count=EXCLUDED.open_high_tolerrance_2perc_count,
        o_eq_h_tolerrance_failed=EXCLUDED.o_eq_h_tolerrance_failed,
        open_low_tolerrance_count=EXCLUDED.open_low_tolerrance_count,
        open_low_tolerrance_2perc_count=EXCLUDED.open_low_tolerrance_2perc_count,
        o_eq_l_tolerrance_failed=EXCLUDED.o_eq_l_tolerrance_failed
    """
        
    values = [
        tuple(list(r))    #  + [datetime.now()]
        for r in rows
    ]

    execute_values(cur, sql, values)

    conn.commit()
    cur.close()
    conn.close()

    print("Data Inserted successfully : ")
# End of update_price_levels()

update_open_eq_high_low()