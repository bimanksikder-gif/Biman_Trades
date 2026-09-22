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
    to_date = datetime.today()
    from_date = to_date - timedelta(days=140)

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

def roc_indicator(close_np):
    roc10 = ta.ROC(close_np, timeperiod=10)
    roc21 = ta.ROC(close_np, timeperiod=21)
    roc45 = ta.ROC(close_np, timeperiod=45)

    if roc10[-1] > roc21[-1] and roc10[-2] < roc21[-2]:
        roc10_cross = "ROC_10 crossed Above 21"
    elif roc10[-1] < roc21[-1] and roc10[-2] > roc21[-2]:
        roc10_cross = "ROC_10 crossed Below 21"
    else:
        roc10_cross = "-"

    if roc21[-1] > roc45[-1] and roc21[-2] < roc45[-2]:
        roc21_cross = "ROC_21 crossed Above 45"
    elif roc21[-1] < roc45[-1] and roc21[-2] > roc45[-2]:
        roc21_cross = "ROC_21 crossed Below 45"
    else:
        roc21_cross = "-"

    roc_cross = ", ".join(filter(lambda x: x != "-", [roc10_cross, roc21_cross]))

    return round(roc10[-1], 2), round(roc21[-1], 2), round(roc45[-1], 2), roc_cross
# End of roc_indicator(close_np)

def cpr_indicator(high, low, close):
    if close in (None, 0):
        return None

    pivot = (high + low + close) / 3
    bottom_central = (high + low) / 2
    top_central = 2 * pivot - bottom_central
    top_to_bottom_diff = top_central - bottom_central
    # range_perc = (top_to_bottom_diff / close) * 100

    return round(pivot, 2), round(top_central, 2), round(bottom_central, 2)
# End of cpr_indicator(high, low, close)


def rsi_indicator(close_prices):
    rsi_5 = ta.RSI(close_prices, timeperiod=5)
    rsi_15 = ta.RSI(close_prices, timeperiod=15)
    rsi_30 = ta.RSI(close_prices, timeperiod=30)

    rsi5_cross = "RSI_5 crossed Above RSI_15" if rsi_5[-1] > rsi_15[-1] and rsi_5[-2] < rsi_15[-2] else "-"
    rsi5_cross = "RSI_5 crossed Below RSI_15" if rsi_5[-1] < rsi_15[-1] and rsi_5[-2] > rsi_15[-2] else rsi5_cross
    rsi15_cross = "RSI_15 crossed Above RSI_30" if rsi_15[-1] > rsi_30[-1] and rsi_15[-2] < rsi_30[-2] else "-"
    rsi15_cross = "RSI_15 crossed Below RSI_30" if rsi_15[-1] < rsi_30[-1] and rsi_15[-2] > rsi_30[-2] else rsi15_cross

    rsi_cross = ", ".join(filter(lambda x: x != "-", [rsi5_cross, rsi15_cross]))

    return round(rsi_5[-1], 2), round(rsi_15[-1], 2), round(rsi_30[-1], 2), rsi_cross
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

    return round(bb_h[-1], 2), round(ema_21[-1], 2), round(bb_l[-1], 2), bb_cross
#End of bb_indicator(close_prices)

def ema_indicator(close_prices, ema21) :
    ema_5 = ta.EMA(close_prices, timeperiod=5)
    ema_10 = ta.EMA(close_prices, timeperiod=10)
    ema_30 = ta.EMA(close_prices, timeperiod=30)
    ema_50 = ta.EMA(close_prices, timeperiod=50)

    ema5_cross = "EMA_5 crossed Above EMA_21" if ema_5[-1] > ema21 and ema_5[-2] < ema21 else "-"
    ema5_cross = "EMA_5 crossed Below EMA_21" if ema_5[-1] < ema21 and ema_5[-2] > ema21 else ema5_cross
    ema10_cross = "EMA_10 crossed Above EMA_21" if ema_10[-1] > ema21 and ema_10[-2] < ema21 else "-"
    ema10_cross = "EMA_10 crossed Below EMA_21" if ema_10[-1] < ema21 and ema_10[-2] > ema21 else ema10_cross
    ema21_cross = "EMA_21 crossed Above EMA_30" if ema21 > ema_30[-1] and ema21 < ema_30[-2] else "-"
    ema21_cross = "EMA_21 crossed Below EMA_30" if ema21 < ema_30[-1] and ema21 > ema_30[-2] else ema21_cross
    ema50_cross = "EMA_21 crossed Above EMA_50" if ema21 > ema_50[-1] and ema21 < ema_50[-2] else "-"
    ema50_cross = "EMA_21 crossed Below EMA_50" if ema21 < ema_50[-1] and ema21 > ema_50[-2] else ema50_cross
    
    ema_cross = ", ".join(filter(lambda x: x != "-", [ema5_cross, ema10_cross, ema21_cross, ema50_cross]))

    return round(ema_5[-1], 2), round(ema_10[-1], 2), round(ema_30[-1], 2), round(ema_50[-1], 2), ema_cross
# End of ema_indicator(close_prices)

def volume_indicator(volume_prices):
    vol_pre1 = volume_prices[-1]
    vol_pre2 = volume_prices[-2]
    vol_pre3 = volume_prices[-3]
    vol_pre4 = volume_prices[-4]
    sma_14 = ta.SMA(volume_prices, timeperiod=14)

    vol_cross1 = "Volume1 very Low" if vol_pre1 < sma_14[-1]/2 else "Volume1 Double MA" if vol_pre1 > 2*sma_14[-1] else "-"
    vol_cross2 = "Volume2 very Low" if vol_pre2 < sma_14[-2]/2 else "Volume2 Double MA" if vol_pre2 > 2*sma_14[-2] else "-"
    vol_cross3 = "Volume3 very Low" if vol_pre3 < sma_14[-3]/2 else "Volume3 Double MA" if vol_pre3 > 2*sma_14[-3] else "-"
    vol_cross4 = "Volume4 very Low" if vol_pre4 < sma_14[-4]/2 else "Volume4 Double MA" if vol_pre4 > 2*sma_14[-4] else "-"

    vol_cross = ", ".join(filter(lambda x: x != "-", [vol_cross1, vol_cross2, vol_cross3, vol_cross4]))

    return round(sma_14[-1], 2), vol_cross
# End of volume_indicator(volume_prices)
    

def gather_indicators(ex_seg="NSE_EQ", security_id="7358"):
    daily_data = collect_daily_data(ex_seg=ex_seg, security_id=security_id)
    if daily_data is None or daily_data.empty:
        print(f"No data available for security ID: {security_id}")
        return None

    all_indicators = {}

    l_open = daily_data['open'].iloc[-1]
    l_high = daily_data['high'].iloc[-1]
    l_low = daily_data['low'].iloc[-1]
    l_close = daily_data['close'].iloc[-1]
    l_volume = daily_data['volume'].iloc[-1]

    pre_open = daily_data['open'].iloc[-2]
    pre_high = daily_data['high'].iloc[-2]
    pre_low = daily_data['low'].iloc[-2]
    pre_close = daily_data['close'].iloc[-2]
    pre_volume = daily_data['volume'].iloc[-2]

    close_np = pd.Series(daily_data["close"]).to_numpy(dtype="double")
    high_np = pd.Series(daily_data["high"]).to_numpy(dtype="double")
    low_np = pd.Series(daily_data["low"]).to_numpy(dtype="double")
    volume_np = pd.Series(daily_data["volume"]).to_numpy(dtype="double")

    rsi_5, rsi_15, rsi_30, rsi_cross = rsi_indicator(close_np)
    bb_h, ema_21, bb_l, bb_cross = bb_indicator(close_np)
    ema_5, ema_10, ema_30, ema_50, ema_cross = ema_indicator(close_np, ema_21)
    ema_distance = (l_close-ema_21)/ema_21 * 100
    vol_ma, vol_cross = volume_indicator(volume_np)
    roc10, roc21, roc45, roc_cross = roc_indicator(close_np)
    atr = round(ta.ATR(high_np, low_np, close_np, timeperiod=14)[-1], 2)
    cpr_pivot, cpr_top, cpr_bottom = cpr_indicator(l_high, l_low, l_close)

    # macd, macdsignal, macdhist = ta.MACD(close_np, fastperiod=12, slowperiod=26, signalperiod=9)
    # print(f"MACD: {round(macd[-1], 2)}, MACD Signal: {round(macdsignal[-1], 2)}, MACD Hist: {round(macdhist[-1], 2)}")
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

    all_indicators.update({"l_close": float(l_close)})
    all_indicators.update({"ema_distance_perc": float(round(ema_distance, 2))})
    all_indicators.update({"volume_cross": vol_cross})
    all_indicators.update({"rsi_cross": rsi_cross})
    all_indicators.update({"ema_cross": ema_cross})
    all_indicators.update({"bb_cross": bb_cross})
    all_indicators.update({"roc_cross": roc_cross})
    all_indicators.update({"cpr_pivot": float(cpr_pivot)})
    all_indicators.update({"cpr_top": float(cpr_top)})
    all_indicators.update({"cpr_bottom": float(cpr_bottom)})
    all_indicators.update({"atr": float(atr)})
    all_indicators.update({"l_open": float(l_open)})
    all_indicators.update({"l_high": float(l_high)})
    all_indicators.update({"l_low": float(l_low)})
    all_indicators.update({"rsi_15": float(rsi_15)})
    all_indicators.update({"rsi_30": float(rsi_30)})
    all_indicators.update({"ema_21": float(ema_21)})
    all_indicators.update({"rsi_5": float(rsi_5)})
    all_indicators.update({"ema_5": float(ema_5)})
    all_indicators.update({"ema_10": float(ema_10)})
    all_indicators.update({"ema_30": float(ema_30)})
    all_indicators.update({"ema_50": float(ema_50)})
    all_indicators.update({"bb_h": float(bb_h)})
    all_indicators.update({"bb_l": float(bb_l)})
    all_indicators.update({"CCI": float(CCI)})
    all_indicators.update({"stochK": float(stochK)})
    all_indicators.update({"stochD": float(round(slowd[-1], 2))})
    all_indicators.update({"l_volume": int(l_volume)})
    all_indicators.update({"volume_ma": float(vol_ma)})
    all_indicators.update({"roc10": float(roc10)})
    all_indicators.update({"roc21": float(roc21)})
    all_indicators.update({"roc45": float(roc45)})
    all_indicators.update({"pre_close": float(pre_close)})
    all_indicators.update({"pre_open": float(pre_open)})
    all_indicators.update({"pre_high": float(pre_high)})
    all_indicators.update({"pre_low": float(pre_low)})
    all_indicators.update({"pre_volume": int(pre_volume)})

    # print(f"Indicators for security ID {security_id}: {all_indicators}")

    return all_indicators
#End of gather_indicators(ex_seg="NSE_EQ", security_id="7358")    

'''
1. CCI-Commodity Channel Index; Length-14, CCI>110
2. Stochastic; K-5, D-1, smoths-3, Upper-55
'''


# gather_indicators(ex_seg="NSE_EQ", security_id="7358")