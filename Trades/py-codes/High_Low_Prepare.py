from pathlib import Path

import requests
from datetime import datetime, timedelta
import pandas as pd
import talib as ta
import sys
sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")
import config

DHAN_CLIENT_ID = config.Biman.DHAN_CLIENT_ID
DHAN_ACCESS_TOKEN = config.Biman.DHAN_ACCESS_TOKEN

def collect_daily_data(ex_seg="NSE_EQ", security_id="7358"):   # SBIN=3045, DATAPATTNS=7358
    file_path = Path("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes\\config.py")
    epoch_time = file_path.stat().st_mtime
    file_time = datetime.fromtimestamp(epoch_time)
    to_date = datetime.today()
    if (to_date - file_time).days > 0 :
        print("Access token is expired. Please update the access token in config.py")
        exit()
    
    from_date = to_date - timedelta(days=100)
    if ex_seg.split("_")[-1] == "EQ" :
        instrument = "EQUITY"

    url = "https://api.dhan.co/v2/charts/historical"

    payload = {
        "securityId": str(security_id),
        "exchangeSegment": ex_seg,
        "instrument": instrument,
        "expiryCode": 0,
        "oi": False,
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
        "date": pd.to_datetime(data["timestamp"], unit="s"),
        "open": data["open"],
        "high": data["high"],
        "low": data["low"],
        "close": data["close"],
        "volume": data["volume"]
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
            "volume":"sum"
        })
        .dropna()
        .reset_index()
    )
# End of create_resampled_df(df, freq)

# -------  Gather prominent Highs and Lows   ----------------
def high_low_prices(df):
    high_prices = df["high"].tolist()
    low_prices = df["low"].tolist()

    imp_high = {}
    imp_low = {}

    n = len(high_prices)
    
    for i in range(4,n-1):
        kotodur = min(5, n-i)            # it will make check last 3 or 2 or 1 candle also
        if high_prices[i] > max(high_prices[i-4:i]) and high_prices[i] > max(high_prices[i+1:i+kotodur]):
            imp_high.update({i:high_prices[i]})
        if low_prices[i] < min(low_prices[i-4:i]) and low_prices[i] < min(low_prices[i+1:i+kotodur]):
            imp_low.update({i:low_prices[i]})

    # high_prices[i-4:i] reaches till i-1, but why ? Tried with [i-4:i], but it was not considering high_prices[i-1]
    # this logic seems working fine - capturing only very prominent high and lows
    high_tuple = tuple(imp_high.items())
    low_tuple = tuple(imp_low.items())

    return high_tuple, low_tuple
# End of high_low_prices(df)

def distance_calc(first:float, second:float):
    return round(((first - second) / second*100), 2) if second!=0 else 0

#   --------    Main Function to gather all indicators  ------------
def gather_indicators(input:list):
    ex_seg = input[0]
    sec_id = input[-1]

    daily_data = collect_daily_data(ex_seg=ex_seg, security_id=sec_id)

    if daily_data is None or daily_data.empty:
        print(f"No data available for security ID: {sec_id} in exchange segment: {ex_seg}")
        return None
    # exit()

    imp_high, imp_low = high_low_prices(daily_data)

    if imp_high == () and imp_low == () :
        return None
    
    close_np = pd.Series(daily_data["close"]).to_numpy(dtype="double")
    volume_np = pd.Series(daily_data["volume"]).to_numpy(dtype="double")

    vol_ma = ta.SMA(volume_np, timeperiod=14)
    bb_h, ema_21, bb_l = ta.BBANDS(close_np, timeperiod=21, matype=1)    # 0=SMA, 1=EMA, 2=WMA
    rsi14 = ta.RSI(close_np, timeperiod=14)
    # rsi_ma = ta.SMA(rsi14, timeperiod=14)
    macd, macd_signal, macd_hist = ta.MACD(close_np, fastperiod=12, slowperiod=26, signalperiod=9)

    # def trend_bb(pre_price:float, price:float, nxt_price:float, h_l:str):
    #     trend1 = "-"

    #     trend1 = 'Bear-Reversal' if pre_price<price>nxt_price and h_l=='High' else trend
    #     trend1 = 'Bear-Retracement' if pre_price<price>nxt_price and h_l=='Low' else trend
    #     trend1 = 'Up trend' if pre_price<price<nxt_price and h_l=='High' else trend
    #     trend1 = 'Up trend' if pre_price<price<nxt_price and h_l=='Low' else trend
    #     trend1 = 'Down trend' if pre_price>price>nxt_price and h_l=='High' else trend
    #     trend1 = 'Down trend' if pre_price>price>nxt_price and h_l=='Low' else trend
    #     trend1 = 'Bull-Retracement' if pre_price>price<nxt_price  and h_l=='High' else trend
    #     trend1 = 'Bull-Reversal' if pre_price>price<nxt_price  and h_l=='Low' else trend

    #     print("trend_bb", trend1)
    #     return trend1

    def internal_row(price:float, idx:int, high_low:str, trend:str) :
        kobe = str(daily_data['date'][idx+1]).split(" ")[0]
        vol = daily_data["volume"][idx]
        pre_vol = daily_data['volume'][idx-1]
        nxt_vol = daily_data['volume'][idx+1]
        vol_ma_idx = round(vol_ma[idx],2)
        distance_ema = distance_calc(price, ema_21[idx])
        distance_ema_pre = distance_calc(price, ema_21[idx-1])
        distance_ema_nxt = distance_calc(price, ema_21[idx+1])
        distance_macd = distance_calc(macd_signal[idx], macd[idx])
        distance_macd_pre = distance_calc(macd_signal[idx-1], macd[idx-1])
        distance_macd_nxt = distance_calc(macd_signal[idx+1], macd[idx+1])
        rsi = rsi14[idx]

        internal_dict.update({'dates':kobe})
        internal_dict.update({'price':float(price)})
        internal_dict.update({'high_low':str(high_low)})
        internal_dict.update({'trend':str(trend)})
        internal_dict.update({'volume':int(vol)})
        internal_dict.update({'volume_pre':int(pre_vol)})
        internal_dict.update({'volume_nxt':int(nxt_vol)})
        internal_dict.update({'volume_ma':float(vol_ma_idx)})
        internal_dict.update({'distance_ema':float(distance_ema)})
        internal_dict.update({'distance_ema_pre':float(distance_ema_pre)})
        internal_dict.update({'distance_ema_nxt':float(distance_ema_nxt)})
        internal_dict.update({'macd':float(round(macd[idx],2))})
        internal_dict.update({'distance_macd':float(distance_macd)})
        internal_dict.update({'distance_macd_pre':float(distance_macd_pre)})
        internal_dict.update({'distance_macd_nxt':float(distance_macd_nxt)})
        internal_dict.update({'distance_bb':float(distance_bb)})
        internal_dict.update({'distance_bb_pre':float(distance_bb_pre)})
        internal_dict.update({'distance_bb_nxt':float(distance_bb_nxt)})
        internal_dict.update({'rsi':float(round(rsi,2))})

        return internal_dict
    # End of internal_row(price:float, idx:int, high_low:str, trend:str)

    final_dict = []
    h, l = len(imp_high), len(imp_low)
    i, j = 0, 0

    while i<h and j<l :
        internal_dict = {}
        distance_bb, distance_bb_pre, distance_bb_nxt = 0, 0, 0
        trend = "-"
        price = 0

        if imp_high[i][0] >= imp_low[j][0]:
            idx = imp_low[j][0]
            price = imp_low[j][1]
            high_low = 'High-Low' if imp_high[i][0] == imp_low[j][0] else "Low" if imp_high[i][0] > imp_low[j][0] else "-"
            distance_bb = distance_calc(price, bb_l[idx])
            distance_bb_pre, distance_bb_nxt = distance_calc(price, bb_l[idx-1]), distance_calc(price, bb_l[idx+1])
            if j < l-2 :
                trend = "Bull-Reversal" if imp_low[j-1][1] > price < imp_low[j+1][1] else trend
                trend = "Down Trend" if imp_low[j-1][1] < price < imp_low[j+1][1] else trend
                trend = "Up Trend" if imp_low[j-1][1] > price > imp_low[j+1][1] else trend
                trend = "Bull-Retracement" if imp_low[j-1][1] < price > imp_low[j+1][1] else trend

            final_dict.append(internal_row(price, idx, high_low, trend))
            j = j+1

        else :                # imp_high[i][0] < imp_low[j][0]:
            idx = imp_high[i][0]
            price = imp_high[i][1]
            high_low = 'High'
            distance_bb = distance_calc(price, bb_h[idx])
            distance_bb_pre, distance_bb_nxt = distance_calc(price, bb_h[idx-1]), distance_calc(price, bb_h[idx+1])
            if i < h-2 :
                trend = "Bear-Reversal" if imp_high[i-1][1] > price < imp_high[i+1][1] else trend
                trend = "Up Trend" if imp_high[i-1][1] > price > imp_high[i+1][1] else trend
                trend = "Down Trend" if imp_high[i-1][1] < price < imp_high[i+1][1] else trend
                trend = "Bear-Retracement" if imp_high[i-1][1] < price > imp_high[i+1][1] else trend

            final_dict.append(internal_row(price, idx, high_low, trend))
            i = i+1

        # print(trend)
    # print(final_dict)
    # exit()
            
    return final_dict
# gather_indicators(['NSE_EQ', '13061'])
# print(gather_indicators(['NSE_EQ', '17388']))

# "17388"	"ADANIPOWER"
# "7358"	"DATAPATTNS"
# "13061"   "360ONE"
