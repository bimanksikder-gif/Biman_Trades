from pathlib import Path
import requests
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import talib as ta
# import webbrowser
import warnings

import sys
sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")
import config

warnings.filterwarnings("ignore", category=FutureWarning)

# logging.basicConfig(filename='./Log/BTST.log', level=logging.INFO, filemode='a', format='%(asctime)s - %(levelname)s - %(message)s')

'''  --------------  BTST  Strategy  -----------------
1. Check after 3 pm
2. Today candle should be green; close>open
3. Stock is in uptrend in 1D, 1H and 15min candle
4. RSI_21 > 55 and RSI_21 < 75
5. Any break-out kind of situation on 15min chart
6. 3 to 1:15 candle must be green and volume should be increasing > more than Volume_MA
7. CCI-Commodity Channel Index; Length-14, CCI>110
8. Stochastic; K-5, D-1, smoths-3, Upper-55

Book profit of 1% to 1.5%.
SL - low between 2:30 and 3:00 pm OR 0.80% OR low of 3pm candle of 15min.
Check NSE sentiment as well.
a) Check last 3 candles of 15min; volume and price should be increasing. Volume is more important than price.
'''


html_file = "D:/Trade/Algo-Trade/Django-app/trade_venv1/Biman_Trades/Trades/html/BTST.html"

DHAN_CLIENT_ID = config.Biman.DHAN_CLIENT_ID
DHAN_ACCESS_TOKEN = config.Biman.DHAN_ACCESS_TOKEN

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


to_date = datetime.today()
from_date = to_date - timedelta(days=50)

def collect_daily_data(ex_seg="NSE_EQ", security_id="7358"):   # SBIN=3045, DATAPATTNS=7358
    file_path = Path("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes\\config.py")
    epoch_time = file_path.stat().st_mtime
    file_time = datetime.fromtimestamp(epoch_time)
    if (to_date - file_time).days > 0 :
        print("Access token is expired. Please update the access token in config.py")
        exit()

    if ex_seg.split("_")[-1] == "EQ" :
        instrument = "EQUITY"

    url = "https://api.dhan.co/v2/charts/intraday"

    payload = {
        "securityId": security_id,
        "exchangeSegment": ex_seg,
        "instrument": instrument,
        "interval": "15",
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
        "date": pd.to_datetime(data["timestamp"], unit="s", origin='unix', utc=True).tz_convert('Asia/Kolkata'),
        "open": data["open"],
        "high": data["high"],
        "low": data["low"],
        "close": data["close"],
        "volume": data["volume"],
        "oi": data['open_interest']
    })

    df.sort_values("date", inplace=True)

    return df
# End of collect_daily_data(security_id="3045")   # SBIN

def create_resampled_df(df, freq):
    return (
        df
        .set_index("date")
        .resample(freq)
        .agg({
            "open":"first",
            "high":"max",
            "low":"min",
            "close":"last",
            "volume":"sum",
            "oi":"sum"
        })
        .dropna()
        .reset_index()
    )


def nse_CPR(high:list, low:list, close:list):
    def cpr_perc(high: float, low: float, close: float):
        pivot = (high + low + close) / 3
        bottom_central = (high + low) / 2
        top_central = 2 * pivot - bottom_central

        top_to_bottom_diff = top_central - bottom_central
        range_perc = (top_to_bottom_diff / close) * 100

        return f'{round(range_perc, 2)}%; {round(top_to_bottom_diff, 2)}'

    result_patha = {}
    result_patha.update({'Today-CPR':f' # {cpr_perc(high, low, close)};\nToday: High-Close={round(high - close, 2)}; Close-Low={round(close - low, 2)}'})

    return result_patha

# Last three 15min volume>Volume_MA, Close>Open, CCI[14-period]>110, RSI[9-period]>65, Stochastic[K-5,D-1,Smooth-3]>55
# Stock Name	Day Change%	Threshold %	Pre_Close	Pre_High	Pre_Low	LTP	L_High	15min_RSI	15min_CCI	15min_STOCH	Current_CPR	Prev_CPR

def rsi_indicator(close_prices):
    rsi_15 = ta.RSI(close_prices, timeperiod=15)
    rsi_ma = ta.EMA(rsi_15, timeperiod=21)

    rsi_cross = "RSI crossed Up MA" if rsi_15.iloc[-1]>rsi_ma.iloc[-1] and rsi_15.iloc[-2]<rsi_ma.iloc[-2] else "-"
    rsi_cross = "RSI crossed Down MA" if rsi_15.iloc[-1]<rsi_ma.iloc[-1] and rsi_15.iloc[-2]>rsi_ma.iloc[-2] else "-"

    return round(rsi_15.iloc[-1], 2), rsi_cross
# End of rsi_indicator(close_prices)

def bb_indicator(close_prices):
    bb_h, ema_21, bb_l = ta.BBANDS(close_prices, timeperiod=21, matype=1)    # 0=SMA, 1=EMA, 2=WMA
    bb_l1 = bb_l.iloc[-1]
    bb_h1 = bb_h.iloc[-1]
    l_close = close_prices.iloc[-1]

    if l_close > bb_h1 :
        bb_cross = f"Close Above BB_H, {(l_close - bb_h1)/bb_h1*100:.2f}%"
    elif l_close < bb_l1 :
        bb_cross = f"Close Below BB_L, {(l_close - bb_l1)/bb_l1*100:.2f}%"
    else :
        bb_cross = "-"

    bb_distance = (l_close - bb_h1)/bb_h1*100 if l_close>bb_h1 else 0
    bb_distance = (l_close - bb_l1)/bb_l1*100 if l_close<bb_l1 else bb_distance
    
    return round(ema_21.iloc[-1], 2), bb_cross, round(bb_distance, 2)
#End of bb_indicator(close_prices)


def cci_stockd(data:pd.DataFrame):
    close_np = pd.Series(data["close"]).to_numpy(dtype="double")
    high_np = pd.Series(data["high"]).to_numpy(dtype="double")
    low_np = pd.Series(data["low"]).to_numpy(dtype="double")
    CCI = round((ta.CCI(high_np, low_np, close_np, timeperiod=14))[-1], 2)
    slowk, slowd = ta.STOCH(
                high_np, low_np, close_np,
                fastk_period=5,  # lookback period
                slowk_period=3,  # %K smoothing
                slowk_matype=0,  # MA type (0 = SMA)
                slowd_period=3,  # %D smoothing
                slowd_matype=0  # MA type (0 = SMA)
            )
    stochK = round(slowk[-1], 2)

    return CCI, stochK
# End of cci_stockd(data:pd.DataFrame)

def ema_indicator(close_prices, ema21) :
    ema_10 = ta.EMA(close_prices, timeperiod=10)
    ema_30 = ta.EMA(close_prices, timeperiod=30)
    ema_50 = ta.EMA(close_prices, timeperiod=50)

    ema10_cross = "EMA_10 crossed Above EMA_21" if ema_10.iloc[-1] > ema21 and ema_10.iloc[-2] < ema21 else "-"
    ema10_cross = "EMA_10 crossed Below EMA_21" if ema_10.iloc[-1] < ema21 and ema_10.iloc[-2] > ema21 else ema10_cross
    ema21_cross = "EMA_21 crossed Above EMA_30" if ema21 > ema_30.iloc[-1] and ema21 < ema_30.iloc[-2] else "-"
    ema21_cross = "EMA_21 crossed Below EMA_30" if ema21 < ema_30.iloc[-1] and ema21 > ema_30.iloc[-2] else ema21_cross
    ema50_cross = "EMA_21 crossed Above EMA_50" if ema21 > ema_50.iloc[-1] and ema21 < ema_50.iloc[-2] else "-"
    ema50_cross = "EMA_21 crossed Below EMA_50" if ema21 < ema_50.iloc[-1] and ema21 > ema_50.iloc[-2] else ema50_cross
    
    ema_cross = ", ".join(filter(lambda x: x != "-", [ema10_cross, ema21_cross, ema50_cross]))
    ema_distance = round((close_prices.iloc[-1] - ema21)/ema21*100, 2)

    return str(ema_cross), str(ema_distance)
# End of ema_indicator(close_prices)

def volume_indicator(volume_prices:list):
    vol_pre1 = volume_prices.iloc[-1]
    vol_pre2 = volume_prices.iloc[-2]
    vol_pre3 = volume_prices.iloc[-3]
    sma_14 = ta.SMA(volume_prices, timeperiod=14)
    
    vol_cross1 = "Volume1 very Low" if vol_pre1 < sma_14.iloc[-1]/2 else "Volume1 Double MA" if vol_pre1 > 2*sma_14.iloc[-1] else "-"
    vol_cross2 = "Volume2 very Low" if vol_pre2 < sma_14.iloc[-2]/2 else "Volume2 Double MA" if vol_pre2 > 2*sma_14.iloc[-2] else "-"
    vol_cross3 = "Volume3 very Low" if vol_pre3 < sma_14.iloc[-3]/2 else "Volume3 Double MA" if vol_pre3 > 2*sma_14.iloc[-3] else "-"

    vol_cross = ", ".join(filter(lambda x: x != "-", [vol_cross1, vol_cross2, vol_cross3]))

    return vol_cross
# End of volume_indicator(volume_prices)

def btst(exch_seg:str, dhan_sec_id:str, symbol:str):
    final_dict = {}

    # df = get_stock_candidates()

    data_15m = collect_daily_data(ex_seg=exch_seg, security_id=dhan_sec_id)      # SBIN=3045, DATAPATTNS=7358

    if data_15m is None or data_15m.empty:
        # print(f"No data for {symbol}")
        return final_dict

    vol_15_crs = volume_indicator(data_15m['volume'])
    cci_15, stochK_15 = cci_stockd(data_15m)
    rsi_15, rsi_15_cross = rsi_indicator(data_15m['close'])
    ema_15_cross, ema_15_distance = ema_indicator(data_15m['close'], ta.EMA(data_15m['close'], timeperiod=21).iloc[-1])
    
    data_1d = create_resampled_df(data_15m, freq='D')

    ###--- Day candle is green and latest 15min chart is in uptrend   ---###
    #volume_15_ma = round(np.mean(data_15m['volume'][0:]), 2)

    vol_1d_crs = volume_indicator(data_1d['volume'])
    rsi_1d, rsi_1d_cross = rsi_indicator(data_1d['close'])
    ema_1d_21, bb_1d_cross, bb_1d_distance = bb_indicator(data_1d['close'])
    ema_1d_cross, ema_1d_distance = ema_indicator(data_1d['close'], ta.EMA(data_1d['close'], timeperiod=21).iloc[-1])

    final_dict.update({
        'symbol': symbol,
        "vol_15_crs": vol_15_crs,
        "rsi_15": float(rsi_15),
        "rsi_15_cross": rsi_15_cross,
        "ema_15_cross": ema_15_cross,
        "ema_15_distance": ema_15_distance,
        "cci_15": float(cci_15),
        "stochK_15": float(stochK_15),
        "vol_1d_crs": vol_1d_crs,
        "rsi_1d": float(rsi_1d),
        "rsi_1d_cross": rsi_1d_cross,
        "ema_1d_cross": ema_1d_cross,
        "ema_1d_distance": float(ema_1d_distance),
        "bb_1d_cross": bb_1d_cross,
        "bb_1d_distance": float(bb_1d_distance),
    })

    return final_dict

# btst("NSE_EQ", "7358", "DATAPATTNS")   # SBIN=3045, DATAPATTNS=7358
# btst("NSE_EQ", "7099", "SKFINDIA")   # SKFINDIA=7099
# nse_CPR()
#create_html()
