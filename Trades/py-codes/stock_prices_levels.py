"""
important_prices.py
Simple support extraction using 10 years of Dhan daily data.
Replace API credentials and DB settings before use.
"""

import requests
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import config
import time

CLIENT_ID=config.Biman.DHAN_CLIENT_ID
ACCESS_TOKEN=config.Biman.DHAN_ACCESS_TOKEN

DB=config.DB_CONFIG
def get_connection():
    return psycopg2.connect(**DB)

def get_candidate_rows():
    query = """
        SELECT
            sl.symbol,
            sl.dhan_sec_id
        FROM symbols sl
        WHERE exch_seg='NSE_EQ'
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


df_symbol = get_candidate_rows()
SYMBOLS = [(row.get("symbol"), row.get("dhan_sec_id")) for _, row in df_symbol.iterrows()]

# SYMBOLS=[
#     # ("RELIANCE","11536"),
#]

HIST_URL="https://api.dhan.co/v2/charts/historical"
LTP_URL="https://api.dhan.co/v2/marketfeed/ltp"

HEADERS={
    "client-id":CLIENT_ID,
    "access-token":ACCESS_TOKEN,
    "Content-Type":"application/json"
}

def get_history(secid):
    payload={
        "securityId":str(secid),
        "exchangeSegment":"NSE_EQ",
        "instrument":"EQUITY",
        "expiryCode":0,
        "fromDate":"2020-01-01",
        "toDate":pd.Timestamp.today().strftime("%Y-%m-%d")
    }

    r=requests.post(HIST_URL,headers=HEADERS,json=payload,timeout=30)
    time.sleep(.53)
 
    r.raise_for_status()
    j=r.json()
    df=pd.DataFrame({
        "date":pd.to_datetime(j["timestamp"],unit="s"),
        "open":j["open"],
        "high":j["high"],
        "low":j["low"],
        "close":j["close"]
    }).set_index("date")

    return df

def supports(df,n):
    lows=sorted(df["low"].unique())[:n]
    lows+= [None]*(n-len(lows))
    return lows

def ltp(secid):
    p={"NSE_EQ":[int(secid)]}
    r=requests.post(LTP_URL,headers=HEADERS,json=p,timeout=15)
    r.raise_for_status()
    d=r.json()["data"]["NSE_EQ"][str(secid)]
    return d["last_price"]

def nearest(price, levels):
    vals=[x for x in levels if x is not None]
    if not vals:return ""
    return min(vals,key=lambda x:abs(price-x))

conn=psycopg2.connect(**DB)
cur=conn.cursor()

sql="""INSERT INTO stock_prices_levels(
symbol,ltp,ltp_position,
monthly_support1,monthly_support2,monthly_support3,
weekly_support1,weekly_support2,weekly_support3,weekly_support4,
daily_support1,daily_support2,daily_support3,daily_support4,daily_support5,daily_support6)
VALUES %s
ON CONFLICT(symbol) DO UPDATE SET
ltp=excluded.ltp,
ltp_position=excluded.ltp_position,
monthly_support1=excluded.monthly_support1,
monthly_support2=excluded.monthly_support2,
monthly_support3=excluded.monthly_support3,
weekly_support1=excluded.weekly_support1,
weekly_support2=excluded.weekly_support2,
weekly_support3=excluded.weekly_support3,
weekly_support4=excluded.weekly_support4,
daily_support1=excluded.daily_support1,
daily_support2=excluded.daily_support2,
daily_support3=excluded.daily_support3,
daily_support4=excluded.daily_support4,
daily_support5=excluded.daily_support5,
daily_support6=excluded.daily_support6"""

rows=[]

for symbol,secid in SYMBOLS:
    try:
        df=get_history(secid)
        w=df.resample("W").agg({"open":"first","high":"max","low":"min","close":"last"}).dropna()
        m=df.resample("ME").agg({"open":"first","high":"max","low":"min","close":"last"}).dropna()

        ds=supports(df,6)
        ws=supports(w,4)
        ms=supports(m,3)

        price=ltp(secid)
        near=nearest(price,ds+ws+ms)

        rows.append((symbol,price,f"Near {near}",
            float(ms[0]),float(ms[1]),float(ms[2]),
            float(ws[0]),float(ws[1]),float(ws[2]),float(ws[3]),
            float(ds[0]),float(ds[1]),float(ds[2]),float(ds[3]),float(ds[4]),float(ds[5])))
        print(f"Processed {symbol}")
    except Exception as e:
        print(symbol,e)

if rows:
    execute_values(cur,sql,rows)
    conn.commit()

cur.close()
conn.close()
print("Completed.")
