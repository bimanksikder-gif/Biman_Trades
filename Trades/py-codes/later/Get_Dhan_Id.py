# import yfinance as yf
import pandas as pd
import sys
sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")
import config

import psycopg2
from psycopg2.extras import execute_values

instrument_df = pd.read_csv("https://images.dhan.co/api-data/api-scrip-master.csv", low_memory=False, usecols=[0,2,3,5,6,7])

# instrument_df2 = instrument_df[(instrument_df["SEM_EXM_EXCH_ID"] == "NSE") & ((instrument_df["SEM_INSTRUMENT_NAME"] == "EQUITY")|(instrument_df["SEM_INSTRUMENT_NAME"] == "INDEX")|(instrument_df["SEM_INSTRUMENT_NAME"] == "OPTFUT")|(instrument_df["SEM_INSTRUMENT_NAME"] == "OPTIDX"))]
instrument_df2 = instrument_df[
    (instrument_df["SEM_EXM_EXCH_ID"] == "NSE")
    & (instrument_df["SEM_INSTRUMENT_NAME"] == "EQUITY")
].copy()
instrument_df2.drop_duplicates(subset=["SEM_TRADING_SYMBOL"], keep="last", inplace=True)
values = [tuple(x) for x in instrument_df2.to_numpy()]


DB_CONFIG = config.DB_CONFIG
def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def update_symbols_extended(rows: list):
    conn = get_connection()
    cur = conn.cursor()

    sql = """
    INSERT INTO DHAN_ID(
        SEM_EXM_EXCH_ID, SEM_SMST_SECURITY_ID, SEM_INSTRUMENT_NAME, SEM_TRADING_SYMBOL, SEM_LOT_UNITS, SEM_CUSTOM_SYMBOL
    )
    VALUES %s
    ON CONFLICT(SEM_TRADING_SYMBOL)
    DO UPDATE SET
        SEM_EXM_EXCH_ID=EXCLUDED.SEM_EXM_EXCH_ID,
        SEM_SMST_SECURITY_ID=excluded.SEM_SMST_SECURITY_ID,
        SEM_INSTRUMENT_NAME=EXCLUDED.SEM_INSTRUMENT_NAME,
        SEM_TRADING_SYMBOL=EXCLUDED.SEM_TRADING_SYMBOL,
        SEM_LOT_UNITS=EXCLUDED.SEM_LOT_UNITS,
        SEM_CUSTOM_SYMBOL=EXCLUDED.SEM_CUSTOM_SYMBOL
    """

    # values = [
    #     tuple(list(r) + [datetime.now()])
    #     for r in rows
    # ]

    execute_values(cur, sql, rows)

    conn.commit()
    cur.close()
    conn.close()

    # print("Data Inserted successfully : ", rows[0][0])
# End of update_symbols_extended()
update_symbols_extended(values)



# final_list = []
# for item in symbols :
#     yf_ticker = yf.Ticker(item+".NS")
#     if yf_ticker is None:
#         continue
#     sec_id = instrument_df2[(instrument_df2['SEM_TRADING_SYMBOL'] == item)|(instrument_df2['SEM_CUSTOM_SYMBOL'] == item)].iloc[-1]['SEM_SMST_SECURITY_ID']
#     info = yf_ticker.info
#     exdivdate = info.get('exDividendDate')
#     mktcap = int(info.get('marketCap'))
#     divdate = pd.to_datetime(exdivdate, unit='s') if exdivdate else 0
 
#     final_list.append((item, "NSE_EQ", "EQUITY", sec_id, info.get('industry'), info.get('sector'), "", "", divdate, "", "", "", "", mktcap))

# update_symbols_extended(final_list)


# print(values[0:5])

# # print(instrument_df2.head(5))  # SEM_CUSTOM_SYMBOL
# exit()
# # SEM_EXM_EXCH_ID    SEM_SMST_SECURITY_ID   SEM_INSTRUMENT_NAME     SEM_TRADING_SYMBOL    SEM_LOT_UNITS      SEM_CUSTOM_SYMBOL
# df2 = instrument_df2['SEM_TRADING_SYMBOL'].tolist()

# symbols = []
# for index, item in instrument_df2.iterrows():
#     # print(item)
#     # exit()
#     if ("%" in item['SEM_CUSTOM_SYMBOL']) or ("_" in item['SEM_CUSTOM_SYMBOL']):
#         continue
#     else :
#         symbols.append(item['SEM_TRADING_SYMBOL'])

# print("Total Symbols : ", len(symbols))
# exit()

# for i in range(0, len(tradingsymbols)) :
#     sec_id = instrument_df2[(instrument_df2['SEM_TRADING_SYMBOL'] == tradingsymbols[i])|(instrument_df2['SEM_CUSTOM_SYMBOL'] == tradingsymbols[i])].iloc[-1]['SEM_SMST_SECURITY_ID']
#     print(f"\'{tradingsymbols[i]}\':\'{sec_id}\', ", end="")
#     if ((i+1)%4 == 0) and (i != 1) :
#         print("\n", end="")