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
        WHERE market_cap>50000000000    --and symbol like 'DATAPA%'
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

    from_date = to_date - timedelta(days=90)

    url = "https://api.dhan.co/v2/charts/intraday"

    payload = {
        "securityId": security_id,
        "exchangeSegment": 'NSE_EQ',
        "instrument": 'EQUITY',
        "interval": "5",
        "oi": True,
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

def update_open_eq_high_low(rows:tuple):
    # rows = prepare_symbol_counts()

    conn = get_connection()
    cur = conn.cursor()

    sql = """
    INSERT INTO OPEN_EQ_HIGH_LOW_90D(
        symbol,
        dhan_sec_id,
        market_cap,
        price,
        o_eq_h_exact_count,
        o_eq_l_exact_count,
        within_1030_success_count,
        within_1030_fail_count,
        day_success_count,
        day_failed_count,
        o_eq_h_tolerance_count,
        o_eq_l_tolerance_count,
        within_1030_success_tolerance_count,
        within_1030_fail_tolerance_count,
        day_success_tolerance_count,
        day_failed_tolerance_count
    )
    VALUES %s
    ON CONFLICT(symbol)
    DO UPDATE SET
        symbol=EXCLUDED.symbol,
        dhan_sec_id=EXCLUDED.dhan_sec_id,
        market_cap=EXCLUDED.market_cap,
        price=EXCLUDED.price,
        o_eq_h_exact_count=EXCLUDED.o_eq_h_exact_count,
        o_eq_l_exact_count=EXCLUDED.o_eq_l_exact_count,
        within_1030_success_count=EXCLUDED.within_1030_success_count,
        within_1030_fail_count=EXCLUDED.within_1030_fail_count,
        day_success_count=EXCLUDED.day_success_count,
        day_failed_count=EXCLUDED.day_failed_count,
        o_eq_h_tolerance_count=EXCLUDED.o_eq_h_tolerance_count,
        o_eq_l_tolerance_count=EXCLUDED.o_eq_l_tolerance_count,
        within_1030_success_tolerance_count=EXCLUDED.within_1030_success_tolerance_count,
        within_1030_fail_tolerance_count=EXCLUDED.within_1030_fail_tolerance_count,
        day_success_tolerance_count=EXCLUDED.day_success_tolerance_count,
        day_failed_tolerance_count=EXCLUDED.day_failed_tolerance_count
    """
        
    # values = [
    #     tuple(list(r))    #  + [datetime.now()]
    #     for r in rows
    # ]

    execute_values(cur, sql, rows)

    conn.commit()
    cur.close()
    conn.close()

    print("Data Inserted successfully : ")
# End of update_price_levels()

def prepare_symbol_counts():
    stocks = get_symbols()
    tuple_list = []

    for index1, stock_row in stocks.iterrows():
        symbol = stock_row['symbol']
        dhan_sec_id = stock_row['dhan_sec_id']
        market_cap = stock_row['market_cap']
        
        df = collect_daily_data(security_id=dhan_sec_id)
        if df is None or df.empty:
            print(f"No data found for symbol: {symbol}, security ID: {dhan_sec_id}")
            continue

        o_eq_h_exact_count = 0
        o_eq_l_exact_count = 0
        o_eq_h_tolerance_count = 0
        o_eq_l_tolerance_count = 0

        within_1030_fail_count = 0
        within_1030_success_count = 0
        day_failed_count = 0
        day_success_count = 0

        within_1030_fail_tolerance_count = 0
        within_1030_success_tolerance_count = 0
        day_failed_tolerance_count = 0
        day_success_tolerance_count = 0

        print(f"Preparing : {symbol}")
        df['trade_date'] = df['date'].dt.date
        
        for trade_date, day_df in df.groupby('trade_date'):
            candle_915 = day_df[
                (day_df['date'].dt.hour == 9) & (day_df['date'].dt.minute == 15)
            ]
            if candle_915.empty:
                continue

            candle = candle_915.iloc[0]
            open_price = float(candle['open'])
            high_price = float(candle['high'])
            low_price = float(candle['low'])
            close_price = float(candle['close'])
            tolerance = 0.0014 * open_price

            is_open_high_tolerrance = abs(open_price - high_price) <= tolerance
            is_open_low_tolerrance = abs(open_price - low_price) <= tolerance
            if not is_open_high_tolerrance and not is_open_low_tolerrance:
                continue

            after_915 = day_df['date'] > candle['date']
            before_1030 = day_df['date'].dt.time <= datetime.strptime('10:00', '%H:%M').time()
            within_1030 = day_df[after_915 & before_1030]
            after_1030_df = day_df[day_df['date'].dt.time >= datetime.strptime('10:00', '%H:%M').time()]

            half_price = (open_price + close_price) / 2

            if open_price == high_price:
                o_eq_h_exact_count += 1
                if max(within_1030['high']) >= half_price:
                    within_1030_fail_count += 1
                else:
                    within_1030_success_count += 1
                if max(after_1030_df['high']) >= half_price:    # Check if price crosses half_price after 10:30 AM
                    day_failed_count += 1
                else:
                    day_success_count += 1
                
            elif open_price == low_price:
                o_eq_l_exact_count += 1
                if min(within_1030['low']) <= half_price:
                    within_1030_fail_count += 1
                else:
                    within_1030_success_count += 1
                if min(after_1030_df['low']) <= half_price:    # Check if price crosses half_price after 10:30 AM
                    day_failed_count += 1
                else:
                    day_success_count += 1

            elif is_open_high_tolerrance:
                o_eq_h_tolerance_count += 1
                if max(within_1030['high']) >= half_price:
                    within_1030_fail_tolerance_count += 1
                else:
                    within_1030_success_tolerance_count += 1
                if max(after_1030_df['high']) >= half_price:    # Check if price crosses half_price after 10:30 AM
                    day_failed_tolerance_count += 1
                else:
                    day_success_tolerance_count += 1

            elif is_open_low_tolerrance:
                o_eq_l_tolerance_count += 1
                if min(within_1030['low']) <= half_price:
                    within_1030_fail_tolerance_count += 1
                else:
                    within_1030_success_tolerance_count += 1
                if min(after_1030_df['low']) <= half_price:    # Check if price crosses half_price after 10:30 AM
                    day_failed_tolerance_count += 1
                else:
                    day_success_tolerance_count += 1

            else:
                continue

        
        price = float(df.iloc[-1]['close'])

        tuple_list.append((
            symbol,
            dhan_sec_id,
            market_cap,
            price,
            o_eq_h_exact_count,
            o_eq_l_exact_count, 
            within_1030_success_count, 
            within_1030_fail_count,
            day_success_count,
            day_failed_count,
            o_eq_h_tolerance_count,
            o_eq_l_tolerance_count, 
            within_1030_success_tolerance_count, 
            within_1030_fail_tolerance_count, 
            day_success_tolerance_count,
            day_failed_tolerance_count
        ))

        try:
            update_open_eq_high_low(tuple_list)
        except Exception as e:
            print(f"Error occurred while updating data for symbol: {symbol}. Error: {e}")
            print(f"Data to be inserted: {tuple_list}")
            continue
        finally:
            tuple_list.clear()
    # print(tuple_list)
    # exit()

    # return tuple_list

prepare_symbol_counts()



