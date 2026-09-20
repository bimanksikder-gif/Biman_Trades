# Update nifty_option_chain table to store NSE index options greeks
# Delete table time to time
# Do run EVERYDAY at 9:08

from nsepython import *
import pandas as pd
from datetime import datetime
import psycopg2
from psycopg2.extras import execute_values
import sys

sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")

import config

DB_CONFIG = config.DB_CONFIG

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def get_pre_open_price():
    now_str = datetime.now().strftime("%Y-%m-%d")
    pre_open_nifty_df = nse_preopen("NIFTY")       # "NIFTY", "BANKNIFTY", "SME", "FO"(Futures and Options), "OTHERS", "ALL"
    pre_open_banknifty_df = nse_preopen("BANKNIFTY")
    pre_open_fo_df = nse_preopen("FO")     # Stocks with Future and Option

    nifty_df = pd.merge(pre_open_nifty_df, pre_open_banknifty_df, how='outer')  # how='outer'
    final_df = pd.merge(nifty_df, pre_open_fo_df, how='outer')
    final_df["kobe"] = now_str
    no_duplicates = list(set(final_df.itertuples(index=False, name=None)))
    # print(final_df)
    # exit()

    boro_rows = []
    # for item in no_duplicates.itertuples(index=False, name=None):
    for item in no_duplicates:
        # print(item)
        # exit()
        if item[6] > 1 or item[6] < -1 :
            boro_rows.append(item)
    
    # data = list(set(final_df.itertuples(index=False, name=None)))
    data = list(set(boro_rows))
    # print(data)
    # exit()
    
    return data
    
# End of get_pre_open_price()


def pre_open_market_nse() :
    rows = get_pre_open_price()
    # print(rows)
    # exit()

    conn = get_connection()
    cur = conn.cursor()

    '''   Preopen market -------------
        'symbol', 'identifier', 'series', 'purpose', 'lastPrice', 'change',
        'pChange', 'previousClose', 'finalQuantity', 'totalTurnover',
        'marketCap', 'yearHigh', 'yearLow', 'iep', kobe
    '''

    sql = """
    INSERT INTO pre_open_market(
        symbol,
        identifier,
        series,
        purpose,
        lastPrice,
        change,
        pChange,
        previousClose,
        finalQuantity,
        totalTurnover,
        marketCap,
        yearHigh,
        yearLow,
        iep,
        kobe
    )
    VALUES %s
    ON CONFLICT(symbol, kobe)
    DO UPDATE SET
        symbol=EXCLUDED.symbol,
        identifier=EXCLUDED.identifier,
        series=EXCLUDED.series,
        purpose=EXCLUDED.purpose,
        lastPrice=EXCLUDED.lastPrice,
        change=EXCLUDED.change,
        pChange=EXCLUDED.pChange,
        previousClose=EXCLUDED.previousClose,
        finalQuantity=EXCLUDED.finalQuantity,
        totalTurnover=EXCLUDED.totalTurnover,
        marketCap=EXCLUDED.marketCap,
        yearHigh=EXCLUDED.yearHigh,
        yearLow=EXCLUDED.yearLow,
        iep=EXCLUDED.iep,
        kobe=EXCLUDED.kobe
    """

    values = [
        tuple(list(r)) #+ [datetime.now()])
        for r in rows
    ]

    try: 
        execute_values(cur, sql, values)
    except Exception as e:
        print("Error inserting data:", e)
        conn.rollback()

    conn.commit()
    cur.close()
    conn.close()

    print("Data Inserted successfully")


pre_open_market_nse()