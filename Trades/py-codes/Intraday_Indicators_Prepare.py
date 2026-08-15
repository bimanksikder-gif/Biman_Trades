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
        "interval": "5",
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


def rsi_indicator(close_prices):
    rsi_15 = ta.RSI(close_prices, timeperiod=15)
    rsi_ma = ta.EMA(rsi_15, timeperiod=21)

    rsi_cross = "RSI crossed Up MA" if rsi_15[-1]>rsi_ma[-1] and rsi_15[-2]<rsi_ma[-2] else "-"
    rsi_cross = "RSI crossed Down MA" if rsi_15[-1]<rsi_ma[-1] and rsi_15[-2]>rsi_ma[-2] else "-"

    return round(rsi_15[-1], 2), rsi_cross
# End of rsi_indicator(close_prices)

def bb_indicator(close_prices):
    bb_h, ema_21, bb_l = ta.BBANDS(close_prices, timeperiod=21, matype=1)    # 0=SMA, 1=EMA, 2=WMA
    bb_l1 = bb_l[-1]
    bb_h1 = bb_h[-1]
    l_close = close_prices[-1]

    if l_close > bb_h1 :
        bb_cross = f"Close Above BB_H, {(l_close - bb_h1)/bb_h1*100:.2f}%"
    elif l_close < bb_l1 :
        bb_cross = f"Close Below BB_L, {(l_close - bb_l1)/bb_l1*100:.2f}%"
    else :
        bb_cross = "-"

    bb_distance = (l_close - bb_h1)/bb_h1*100 if l_close>bb_h1 else 0
    bb_distance = (l_close - bb_l1)/bb_l1*100 if l_close<bb_l1 else bb_distance
    
    return round(ema_21[-1], 2), bb_cross, bb_distance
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

    ema10_cross = "EMA_10 crossed Above EMA_21" if ema_10[-1] > ema21 and ema_10[-2] < ema21 else "-"
    ema10_cross = "EMA_10 crossed Below EMA_21" if ema_10[-1] < ema21 and ema_10[-2] > ema21 else ema10_cross
    ema21_cross = "EMA_21 crossed Above EMA_30" if ema21 > ema_30[-1] and ema21 < ema_30[-2] else "-"
    ema21_cross = "EMA_21 crossed Below EMA_30" if ema21 < ema_30[-1] and ema21 > ema_30[-2] else ema21_cross
    ema50_cross = "EMA_21 crossed Above EMA_50" if ema21 > ema_50[-1] and ema21 < ema_50[-2] else "-"
    ema50_cross = "EMA_21 crossed Below EMA_50" if ema21 < ema_50[-1] and ema21 > ema_50[-2] else ema50_cross
    
    ema_cross = ", ".join(filter(lambda x: x != "-", [ema10_cross, ema21_cross, ema50_cross]))
    ema_distance = round((close_prices[-1] - ema21)/ema21*100, 2)

    return str(ema_cross), str(ema_distance)
# End of ema_indicator(close_prices)


def volume_indicator(volume_prices):
    vol_pre1 = volume_prices[-1]
    vol_pre2 = volume_prices[-2]
    vol_pre3 = volume_prices[-3]
    sma_14 = ta.SMA(volume_prices, timeperiod=14)

    vol_cross1 = "Volume1 very Low" if vol_pre1 < sma_14[-1]/2 else "Volume1 Double MA" if vol_pre1 > 2*sma_14[-1] else "-"
    vol_cross2 = "Volume2 very Low" if vol_pre2 < sma_14[-2]/2 else "Volume2 Double MA" if vol_pre2 > 2*sma_14[-2] else "-"
    vol_cross3 = "Volume3 very Low" if vol_pre3 < sma_14[-3]/2 else "Volume3 Double MA" if vol_pre3 > 2*sma_14[-3] else "-"

    vol_cross = ", ".join(filter(lambda x: x != "-", [vol_cross1, vol_cross2, vol_cross3]))

    return vol_cross
# End of volume_indicator(volume_prices)


def candle(data:pd.DataFrame):
    l_open = data['open'].iloc[-1]
    l_high = data['high'].iloc[-1]
    l_low = data['low'].iloc[-1]
    ltp = data['close'].iloc[-1]

    pre_open = data['open'].iloc[-2]
    pre_high = data['high'].iloc[-2]
    pre_low = data['low'].iloc[-2]
    pre_close = data['close'].iloc[-2]

    body = abs(ltp - l_open)
    lower_wick = min(l_open, ltp) - l_low
    upper_wick = l_high - max(l_open, ltp)

    candle_cross = "LTP Between pre-body" if min(pre_close, pre_open)<ltp<max(pre_close, pre_open) else "-"
    candle_cross = "LTP Below pre-body" if ltp>max(pre_close, pre_open) else candle_cross
    candle_cross = "LTP Above pre-body" if ltp<min(pre_close, pre_open) else candle_cross
    candle_cross = "LTP Above pre-High" if ltp>pre_high else candle_cross
    candle_cross = "LTP Below pre-Low" if ltp<pre_low else candle_cross

    candle_type = "Big Lower Wick" if lower_wick>4*body else "-"
    candle_type = "Big Uppder Wick" if upper_wick>4*body else candle_type

    return candle_cross, candle_type
# End of candle(data)


def gather_indicators(ex_seg="NSE_EQ", security_id="7358"):
    intra_data = collect_daily_data(ex_seg=ex_seg, security_id=security_id)
    intra_df = pd.DataFrame(intra_data)

    if intra_data is None:
        print(f"No data available for security ID: {security_id}")
        return None


    def prepare_indicators(data):
        l_close = daily_data['close'].iloc[-1]
        # l_oi = daily_data['oi'].iloc[-1]

        close_np = pd.Series(data["close"]).to_numpy(dtype="double")
        high_np = pd.Series(data["high"]).to_numpy(dtype="double")
        low_np = pd.Series(data["low"]).to_numpy(dtype="double")
        volume_np = pd.Series(data["volume"]).to_numpy(dtype="double")

        rsi_15, rsi_cross = rsi_indicator(close_np)
        ema_21, bb_cross, bb_distance = bb_indicator(close_np)
        ema_cross, ema_distance = ema_indicator(close_np, ema_21)
        # ema_distance = (l_close-ema_21)/ema_21 * 100
        vol_cross = volume_indicator(volume_np)
        atr = round(ta.ATR(high_np, low_np, close_np, timeperiod=14)[-1], 2)
    
        return rsi_15, rsi_cross, ema_cross, vol_cross, bb_cross, ema_distance, bb_distance
    # End of prepare_indicators(data)

    fifteen_data = create_resampled_df(intra_data, '15min')
    daily_data = create_resampled_df(intra_data, 'D')

    five_rsi, five_rsi_crs, five_ema_crs, five_vol_crs, five_bb_crs, five_ema_distance, five_bb_distance = prepare_indicators(intra_df)
    fif_rsi, fif_rsi_crs, fif_ema_crs, fif_vol_crs, fif_bb_crs, fif_ema_distance, fif_bb_distance = prepare_indicators(fifteen_data)
    five_candle_crs, five_candle_type = candle(intra_df)
    fif_candle_crs, fif_candle_type = candle(fifteen_data)
    
    d_rsi, d_rsi_crs, d_ema_crs, d_vol_crs, d_bb_crs, d_ema_distance, d_bb_distance = prepare_indicators(daily_data)
    d_candle_crs, d_candle_type = candle(daily_data)
    if intra_data['oi'][0] != 0 :
        fif_oi_change = round((fifteen_data['oi'].iloc[-1] - fifteen_data['oi'].iloc[-2])/fifteen_data['oi'].iloc[-1]*100, 2) 
        d_oi_change = round((daily_data['oi'].iloc[-1] - daily_data['oi'].iloc[-2])/daily_data['oi'].iloc[-1]*100, 2)
    else :
        fif_oi_change, d_oi_change = 0, 0

    
    five_li = [five_rsi, five_rsi_crs, five_ema_crs, five_vol_crs, five_bb_crs, five_ema_distance, five_bb_distance, five_candle_crs, five_candle_type, fif_oi_change]
    fif_li = [fif_rsi, fif_rsi_crs, fif_ema_crs, fif_vol_crs, fif_bb_crs, fif_ema_distance, fif_bb_distance, fif_candle_crs, fif_candle_type]
    day_li = [d_rsi, d_rsi_crs, d_ema_crs, d_vol_crs, d_bb_crs, d_ema_distance, d_bb_distance, d_candle_crs, d_candle_type, d_oi_change]

    final_dict = {'LTP':intra_data['close'].iloc[-1],
                  'Fivemin':five_li,
                  'Fifteenmin':fif_li,
                  'Day':day_li
                  }

    # macd, macdsignal, macdhist = ta.MACD(close_np, fastperiod=12, slowperiod=26, signalperiod=9)
            # print(f"MACD: {round(macd[-1], 2)}, MACD Signal: {round(macdsignal[-1], 2)}, MACD Hist: {round(macdhist[-1], 2)}")


    # print(final_dict)

    return final_dict
#End of gather_indicators(ex_seg="NSE_EQ", security_id="7358")    

'''
1. CCI-Commodity Channel Index; Length-14, CCI>110
2. Stochastic; K-5, D-1, smoths-3, Upper-55
'''

# def prepare_indicators():
#     gather_indicators(ex_seg="NSE_EQ", security_id="317")
#      # 360ONE    13061
#      # DATAPATTNS     7358
#      # BAJFINANCE     317

# prepare_indicators()

