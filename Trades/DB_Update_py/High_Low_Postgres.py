# Update table SYMBOL_HIGH_LOW. It stores highs and lows; may indicates trends and indicator values on those trends
# Do run invery 15 days or 30 days

from datetime import datetime
import pandas as pd
import sys

sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")
import config
import High_Low_Prepare

import psycopg2
from psycopg2.extras import execute_values

DB_CONFIG = config.DB_CONFIG
def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def get_stock_candidates():
    query = f"""
        SELECT exch_seg, dhan_sec_id, symbol
        FROM symbols 
        WHERE exch_seg = 'NSE_EQ'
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


UPDATED_AT = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def update_high_low(rows: list):
    conn = get_connection()
    cur = conn.cursor()

    sql = """
    INSERT INTO SYMBOL_HIGH_LOW(
        symbol,
        dates,
        price,
        high_low,
        trend,
        volume,
        volume_pre,
        volume_nxt,
        volume_ma,
        distance_ema,
        distance_ema_pre,
        distance_ema_nxt,
        macd,
        distance_macd,
        distance_macd_pre,
        distance_macd_nxt,
        distance_bb,
        distance_bb_pre,
        distance_bb_nxt,
        rsi,
        UPDATED_AT
    )
    VALUES %s
    ON CONFLICT(symbol, dates, price, high_low)
    DO UPDATE SET
        symbol=EXCLUDED.symbol,
        dates=EXCLUDED.dates,
        price=EXCLUDED.price,
        high_low=EXCLUDED.high_low,
        trend=EXCLUDED.trend,
        volume=EXCLUDED.volume,
        volume_pre=EXCLUDED.volume_pre,
        volume_nxt=EXCLUDED.volume_nxt,
        volume_ma=EXCLUDED.volume_ma,
        distance_ema=EXCLUDED.distance_ema,
        distance_ema_pre=EXCLUDED.distance_ema_pre,
        distance_ema_nxt=EXCLUDED.distance_ema_nxt,
        macd=EXCLUDED.macd,
        distance_macd=EXCLUDED.distance_macd,
        distance_macd_pre=EXCLUDED.distance_macd_pre,
        distance_macd_nxt=EXCLUDED.distance_macd_nxt,
        distance_bb=EXCLUDED.distance_bb,
        distance_bb_pre=EXCLUDED.distance_bb_pre,
        distance_bb_nxt=EXCLUDED.distance_bb_nxt,
        rsi=EXCLUDED.rsi,
        UPDATED_AT=EXCLUDED.UPDATED_AT
    """

    values = [
        tuple(list(r))    #  + [datetime.now()]
        for r in rows
    ]

    execute_values(cur, sql, values)

    conn.commit()
    cur.close()
    conn.close()

    print("Data Inserted successfully : ", rows[0][0])
# End of update_price_levels()

def ashol_func():
    df = get_stock_candidates()
    # all_rows = []
    for index, row in df.iterrows():
        exch_seg = row['exch_seg']
        dhan_sec_id = row['dhan_sec_id']
        symbol = row['symbol']

        row2=[]
        # internal_row = []
        high_low_dict = High_Low_Prepare.gather_indicators([exch_seg, dhan_sec_id])       #['NSE_EQ', '17388']
        if high_low_dict is None:
            print(f"No data found for symbol: {symbol}, security ID: {dhan_sec_id}")
            continue

        for item in high_low_dict:
            internal_row=[[
                symbol,
                item['dates'],
                item['price'],
                item['high_low'],
                item['trend'],
                item['volume'],
                item['volume_pre'],
                item['volume_nxt'],
                item['volume_ma'],
                item['distance_ema'],
                item['distance_ema_pre'],
                item['distance_ema_nxt'],
                item['macd'],
                item['distance_macd'],
                item['distance_macd_pre'],
                item['distance_macd_nxt'],
                item['distance_bb'],
                item['distance_bb_pre'],
                item['distance_bb_nxt'],
                item['rsi'],
                UPDATED_AT,
            ]]

            # print(internal_row)
            # exit()
            row2 = row2 + internal_row

        # print(row2)
        # exit()
        update_high_low(row2)


ashol_func()
