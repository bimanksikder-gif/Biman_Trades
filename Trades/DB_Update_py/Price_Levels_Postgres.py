# To update table SYMBOL_PRICE_LEVELS to store latest price levels
# Do run on WEEKLY

from datetime import datetime
import pandas as pd
import sys

sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")
import config
import Price_Levels_Prepare

import psycopg2
from psycopg2.extras import execute_values

DB_CONFIG = config.DB_CONFIG
def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def get_stock_candidates():
    query = f"""
        SELECT exch_seg, dhan_sec_id, symbol, industry, sector, nse_index, tag1 as aukat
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

def update_price_levels(rows: list):
    conn = get_connection()
    cur = conn.cursor()

    sql = """
    INSERT INTO SYMBOL_PRICE_LEVELS(
        Symbol,
        nse_index,
        nifty_group,
        industry,
        sector,
        ltp,
        Daily_Supp1,
        Daily_Supp2,
        Daily_Supp3,
        Daily_Resis1,
        Daily_Resis2,
        Daily_Resis3,
        Weekly_Supp1,
        Weekly_Supp2,
        Weekly_Supp3,
        Weekly_Resis1,
        Weekly_Resis2,
        Weekly_Resis3,
        Monthly_Supp1,
        Monthly_Supp2,
        Monthly_Resis1,
        Monthly_Resis2,
        Daily_Weekly_Common,
        Daily_Weekly_Monthly_Common,
        Strong_Daily,
        Strong_Weekly,
        Strong_Monthly,
        Updated_at
    )
    VALUES %s
    ON CONFLICT(symbol)
    DO UPDATE SET
        Symbol=EXCLUDED.Symbol,
		nse_index=EXCLUDED.nse_index,
		nifty_group=EXCLUDED.nifty_group,
		industry=EXCLUDED.industry,
		sector=EXCLUDED.sector,
        ltp=EXCLUDED.ltp,
		Daily_Supp1=EXCLUDED.Daily_Supp1,
		Daily_Supp2=EXCLUDED.Daily_Supp2,
		Daily_Supp3=EXCLUDED.Daily_Supp3,
		Daily_Resis1=EXCLUDED.Daily_Resis1,
		Daily_Resis2=EXCLUDED.Daily_Resis2,
		Daily_Resis3=EXCLUDED.Daily_Resis3,
		Weekly_Supp1=EXCLUDED.Weekly_Supp1,
		Weekly_Supp2=EXCLUDED.Weekly_Supp2,
		Weekly_Supp3=EXCLUDED.Weekly_Supp3,
		Weekly_Resis1=EXCLUDED.Weekly_Resis1,
		Weekly_Resis2=EXCLUDED.Weekly_Resis2,
		Weekly_Resis3=EXCLUDED.Weekly_Resis3,
		Monthly_Supp1=EXCLUDED.Monthly_Supp1,
		Monthly_Supp2=EXCLUDED.Monthly_Supp2,
		Monthly_Resis1=EXCLUDED.Monthly_Resis1,
		Monthly_Resis2=EXCLUDED.Monthly_Resis2,
		Daily_Weekly_Common=EXCLUDED.Daily_Weekly_Common,
		Daily_Weekly_Monthly_Common=EXCLUDED.Daily_Weekly_Monthly_Common,
		Strong_Daily=EXCLUDED.Strong_Daily,
		Strong_Weekly=EXCLUDED.Strong_Weekly,
		Strong_Monthly=EXCLUDED.Strong_Monthly,
		Updated_at=EXCLUDED.Updated_at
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
# End of update_price_levels()

def ashol_func():
    df = get_stock_candidates()
    # all_rows = []
    for index, row in df.iterrows():
        exch_seg = row['exch_seg']
        dhan_sec_id = row['dhan_sec_id']
        symbol = row['symbol']
        industry = row['industry']
        sector = row['sector']
        nse_index = row['nse_index']
        nifty_group = row['aukat']

        row2=[]
        price_levels = Price_Levels_Prepare.main_func([exch_seg, dhan_sec_id])
        if price_levels is None:
            print(f"No price levels found for symbol: {symbol}, security ID: {dhan_sec_id}")
            continue
        # print(symbol, " : ", price_levels.get('LTP'))
        # exit()
        if price_levels:
            row2.append([
                symbol,
                nse_index,
                nifty_group,
                industry,
                sector,
                price_levels.get('LTP'),
                price_levels.get('Daily_Supp1'),
                price_levels.get('Daily_Supp2'),
                price_levels.get('Daily_Supp3'),
                price_levels.get('Daily_Resis1'),
                price_levels.get('Daily_Resis2'),
                price_levels.get('Daily_Resis3'),
                price_levels.get('Weekly_Supp1'),
                price_levels.get('Weekly_Supp2'),
                price_levels.get('Weekly_Supp3'),
                price_levels.get('Weekly_Resis1'),
                price_levels.get('Weekly_Resis2'),
                price_levels.get('Weekly_Resis3'),
                price_levels.get('Monthly_Supp1'),
                price_levels.get('Monthly_Supp2'),
                price_levels.get('Monthly_Resis1'),
                price_levels.get('Monthly_Resis2'),
                str(price_levels.get('Daily_Weekly_Common')),
                str(price_levels.get('Daily_Weekly_Monthly_Common')),
                str(price_levels.get('Strong_Daily')),
                str(price_levels.get('Strong_Weekly')),
                str(price_levels.get('Strong_Monthly')),
                UPDATED_AT
            ])

        update_price_levels(row2)


ashol_func()
