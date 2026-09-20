# To update table stock_indicators to store latest short term indicators for stocks.
# Do run EVERYDAY and INTRADAY

from datetime import datetime
import pandas as pd
import sys

sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")
import config
import Indicators_Prepare

import psycopg2
from psycopg2.extras import execute_values

DB_CONFIG = config.DB_CONFIG
def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def get_stock_candidates():
    query = f"""
        SELECT 'NSE_EQ' as exch_seg, dhan_sec_id, symbol
        FROM stock_fundamentals
        WHERE market_cap>20000000000
        ORDER BY symbol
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

def update_indicators(rows: list):
    conn = get_connection()
    cur = conn.cursor()

    sql = """
    INSERT INTO stock_indicators(
        symbol,
        dhan_sec_id,
        l_close,
        ema_distance_perc,
        volume_cross,
        rsi_cross,
        ema_cross,
        bb_cross,
        roc_cross,
        cpr_pivot,
        cpr_top,
        cpr_bottom,
        atr,
        l_open,
        l_high,
        l_low,
        rsi_15,
        rsi_30,
        ema_21,
        rsi_5,
        ema_5,
        ema_10,
        ema_30,
        ema_50,
        bb_h,
        bb_l,
        CCI,
        stochK,
        stochD,
        l_volume,
        volume_ma,
        roc10,
        roc21,
        roc45,
        pre_close,
        pre_open,
        pre_high,
        pre_low,
        pre_volume,
        updated_at
    )
    VALUES %s
    ON CONFLICT(symbol)
    DO UPDATE SET
        symbol=EXCLUDED.symbol,
        dhan_sec_id=EXCLUDED.dhan_sec_id,
        l_close=EXCLUDED.l_close,
        ema_distance_perc=EXCLUDED.ema_distance_perc,
        volume_cross=EXCLUDED.volume_cross,
        rsi_cross=EXCLUDED.rsi_cross,
        ema_cross=EXCLUDED.ema_cross,
        bb_cross=EXCLUDED.bb_cross,
        roc_cross=EXCLUDED.roc_cross,
        cpr_pivot=EXCLUDED.cpr_pivot,
        cpr_top=EXCLUDED.cpr_top,
        cpr_bottom=EXCLUDED.cpr_bottom,
        atr=EXCLUDED.atr,
        l_open=EXCLUDED.l_open,
        l_high=EXCLUDED.l_high,
        l_low=EXCLUDED.l_low,
        rsi_15=EXCLUDED.rsi_15,
        rsi_30=EXCLUDED.rsi_30,
        ema_21=EXCLUDED.ema_21,
        rsi_5=EXCLUDED.rsi_5,
        ema_5=EXCLUDED.ema_5,
        ema_10=EXCLUDED.ema_10,
        ema_30=EXCLUDED.ema_30,
        ema_50=EXCLUDED.ema_50,
        bb_h=EXCLUDED.bb_h,
        bb_l=EXCLUDED.bb_l,
        CCI=EXCLUDED.CCI,
        stochK=EXCLUDED.stochK,
        stochD=EXCLUDED.stochD,
        l_volume=EXCLUDED.l_volume,
        volume_ma=EXCLUDED.volume_ma,
        roc10=EXCLUDED.roc10,
        roc21=EXCLUDED.roc21,
        roc45=EXCLUDED.roc45,
        pre_close=EXCLUDED.pre_close,
        pre_open=EXCLUDED.pre_open,
        pre_high=EXCLUDED.pre_high,
        pre_low=EXCLUDED.pre_low,
        pre_volume=EXCLUDED.pre_volume,
        updated_at=EXCLUDED.updated_at
    """

    # values = [
    #     tuple(list(r) + [datetime.now()])
    #     for r in rows
    # ]

    execute_values(cur, sql, rows)

    conn.commit()
    cur.close()
    conn.close()

    print("Data Inserted successfully : ", rows[0][0])
# End of update_indicators()

def ashol_func():
    df = get_stock_candidates()
    # all_rows = []
    for index, row in df.iterrows():
        exch_seg = row['exch_seg']
        dhan_sec_id = row['dhan_sec_id']
        symbol = row['symbol']

        row2=[]
        indicators = Indicators_Prepare.gather_indicators(exch_seg, dhan_sec_id)
        if indicators is None:
            print(f"No price levels found for symbol: {symbol}, security ID: {dhan_sec_id}")
            continue
        # print(symbol, " : ", indicators.get('LTP'))
        # exit()
        if indicators:
            row2.append([
                symbol,
                dhan_sec_id,
                indicators.get('l_close'),
                indicators.get('ema_distance_perc'),
                indicators.get('volume_cross'),
                indicators.get('rsi_cross'),
                indicators.get('ema_cross'),
                indicators.get('bb_cross'),
                indicators.get('roc_cross'),
                indicators.get('cpr_pivot'),
                indicators.get('cpr_top'),
                indicators.get('cpr_bottom'),
                indicators.get('atr'),
                indicators.get('l_open'),
                indicators.get('l_high'),
                indicators.get('l_low'),
                indicators.get('rsi_15'),
                indicators.get('rsi_30'),
                indicators.get('ema_21'),
                indicators.get('rsi_5'),
                indicators.get('ema_5'),
                indicators.get('ema_10'),
                indicators.get('ema_30'),
                indicators.get('ema_50'),
                indicators.get('bb_h'),
                indicators.get('bb_l'),
                indicators.get('CCI'),
                indicators.get('stochK'),
                indicators.get('stochD'),
                indicators.get('l_volume'),
                indicators.get('volume_ma'),
                indicators.get('roc10'),
                indicators.get('roc21'),
                indicators.get('roc45'),
                indicators.get('pre_close'),
                indicators.get('pre_open'),
                indicators.get('pre_high'),
                indicators.get('pre_low'),
                indicators.get('pre_volume'),
                UPDATED_AT
            ])
            try:
                update_indicators([row2[0]])
            except Exception as e:
                print(f"Error inserting data for symbol: {symbol}, security ID: {dhan_sec_id}. Error: {e}")
                print("Row data:", row2[0])
                print("======================================")
            row2.clear()  # Clear the list for the next iteration

    # update_indicators(row2)


ashol_func()
