# Update table NSE_Bulk_Block_Orders with latest Bulk and Block orders
# This must run daily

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

def get_latest_date(bulk_block='Bulk'):
    query = f"""
        SELECT
            distinct date_kobe
        FROM NSE_Bulk_Block_Orders
        where bulk_block = '{bulk_block}'
        ORDER BY date_kobe asc;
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

UPDATED_AT = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def bulk_block_merge(bulk:pd.DataFrame, block:pd.DataFrame):

    '''
     Block list :  Index(['Date', 'Symbol', 'Security Name', 'Client Name', 'Buy/Sell',
       'Quantity Traded', 'Trade Price / Wght. Avg. Price'],
      dtype='str')
    Index list :  Index(['Date', 'Symbol', 'Security Name', 'Client Name', 'Buy/Sell',
       'Quantity Traded', 'Trade Price / Wght. Avg. Price', 'Remarks'],
      dtype='str')
    '''
    # print("Len:",len(bulk['Date']))
    # print("Dates:",bulk['Date'][0])
    block['Bulk_Block'] = "Block"
    block['updated_at'] = UPDATED_AT
    bulk['Bulk_Block'] = "Bulk"
    bulk['Remarks'] = "Apatoto kono remark nei"
    bulk['updated_at'] = UPDATED_AT
    final_df = pd.merge(bulk, block, how='outer')
    # print(block.keys())
    # print(block.tail)
    # print(final_df.keys())
    # exit()

    return final_df

# End of bulk_block_merge(bulk:pd.DataFrame, block:pd.DataFrame)

def get_bulk_deals():
    bulk_date_rows = get_latest_date('Bulk')
    block_date_rows = get_latest_date('Block')

    bulk_date_latest = bulk_date_rows.iloc[-1]
    bulk_db_latest_date = bulk_date_latest.get("date_kobe")
    block_date_latest = bulk_date_rows.iloc[-1]
    block_db_latest_date = block_date_latest.get("date_kobe")

    bulk_orders = get_bulkdeals()
    block_orders = get_blockdeals()
    # print(bulk_orders['Symbol'][0])
    # print(block_orders['Symbol'][0])
    # exit()
    bulk_date = bulk_orders['Date'].iloc[-1]
    block_date = block_orders['Date'].iloc[-1]

    if bulk_date <= bulk_db_latest_date:
        print("Latest Date's data is updated in NSE_Bulk_Block_Orders")
        exit()
    
    if block_date != "NO RECORDS" :
        df = bulk_block_merge(bulk_orders, block_orders)
    else:
        bulk_orders['Bulk_Block'] = "Bulk"
        bulk_orders['Remarks'] = "Apatoto kono remark nei"
        bulk_orders['updated_at'] = UPDATED_AT
        df = bulk_orders

    # data = [dict(zip(keys_all, row)) for row in df]
    data = list(df.itertuples(index=False, name=None))
    # print(data)
    print("Tuples returned")
    return data

# End of get_bulk_deals()



# ==========================================================
# UPSERT
# ==========================================================

def upsert_bulk_block_orders():
    rows = get_bulk_deals()
    # print(len(rows))
    # exit()
    conn = get_connection()
    cur = conn.cursor()

    '''
    'Date', 'Symbol', 'Security Name', 'Client Name', 'Buy/Sell',
       'Quantity Traded', 'Trade Price / Wght. Avg. Price', 'Remarks',
       'Bulk_Block'
    '''

    sql = """
    INSERT INTO NSE_Bulk_Block_Orders(
        Date_kobe,
        Symbol,
        Security_Name,
        Client_Name,
        Buy_Sell,
        Quantity_Traded,
        Trade_Price_Wght_Avg_Price,
        Remarks,
        Bulk_Block,
        updated_at
    )
    VALUES %s
    """

    # values = [
    #     tuple(list(r) + [datetime.now()])
    #     for r in rows
    # ]

    execute_values(cur, sql, rows)

    conn.commit()
    cur.close()
    conn.close()

    print("Data Inserted successfully into table NSE_Bulk_Block_Orders")

upsert_bulk_block_orders()
