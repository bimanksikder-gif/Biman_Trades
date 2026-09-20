# Update table short_sell_orders_nse with data of short selling stocks.
# Must run everyday.

from nsepython import *
import pandas as pd
from datetime import datetime, timedelta
import psycopg2
from psycopg2.extras import execute_values
import sys

sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")

import config

DB_CONFIG = config.DB_CONFIG

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

'''
Both bulk and block deals involve large transactions by institutional investors or high-net-worth individuals, 
but they differ in execution windows, visibility, and trade sizes. Bulk deals occur during regular market hours 
and are immediately visible to retail investors, 
whereas block deals happen in a separate, private, 15-minute morning or afternoon window to prevent sudden price shocks
Bulk deals are typically smaller than block deals, which require a minimum of 5 lakh shares or Rs. 5 crore in value.
Block deals are often Exceeds 500,000 shares OR has a total value of more than ₹10 crores.
'''


def get_short_deals():
    # For short selling
    df = nse_largedeals("short_deals")

    # data = [dict(zip(keys_all, row)) for row in df]
    data = list(df.itertuples(index=False, name=None))
    # print(data)
    print("Tuples returned")
    return data

# End of get_bulk_deals()


# ==========================================================
# UPSERT
# ==========================================================

def upsert_short_sell_orders():
    rows = get_short_deals()
    # print(len(rows))
    # exit()
    conn = get_connection()
    cur = conn.cursor()

    '''
    'buySell', 'clientName', 'date', 'name', 'qty', 'remarks', 'symbol',
       'watp'
    '''
    sql = """
    INSERT INTO SHORT_SELL_ORDERS_NSE(
        buySell,
        clientName,
        date_kobe,
        security_name,
        qty,
        Remarks,
        symbol,
        watp
    )
    VALUES %s
    """

    # values = [
    #     tuple(list(r) + [datetime.now()])
    #     for r in rows
    # ]

    try :
        execute_values(cur, sql, rows)
        print("Data Inserted successfully into table SHORT_SELL_ORDERS_NSE")
    except Exception as e :
        print("Kichhu ekta error eshechhe : ", e)
    
    conn.commit()
    cur.close()
    conn.close()

    

upsert_short_sell_orders()
