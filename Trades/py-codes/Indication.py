import pandas as pd
import talib

def candle_cross_indication(barchart:list):
    candle_open = 0.0
    candle_high = 0.0
    candle_low = 0.0
    candle_close = 0.0
    starttm = 0.0
    indication = "-"
    last_price = barchart['close'].iloc[-1]
    prev_close = barchart['close'].iloc[-2]

    for i in range(1, 11):

        prev_body = abs(barchart['open'].iloc[-1-i] - barchart['close'].iloc[-1-i])
        later_body = abs(barchart['open'].iloc[-i] - barchart['close'].iloc[-1])

        if ((barchart['low'].iloc[-1-i] > barchart['low'].iloc[-i]) & (barchart['high'].iloc[-1-i] < barchart['high'].iloc[-i]) & (later_body > prev_body)) :
            candle_open = barchart['open'].iloc[-i]
            candle_high = barchart['high'].iloc[-i]
            candle_low = barchart['low'].iloc[-i]
            candle_close = barchart['close'].iloc[-i]
            starttm = barchart['timestamp'].iloc[-i]
            break
        else:
            continue

    if candle_low != 0:
        if (last_price < candle_low) & (prev_close > candle_low):
            indication = str(i) + "LTP below "
        if (last_price > candle_high) & (prev_close < candle_high):
            indication = str(i) + "LTP up "

    returnlst = (candle_open, candle_high, candle_low, candle_close, starttm, indication)
    return returnlst
# ----------------------- End of candle_cross_indication() ---------------------------------

def ema_crossed(candlechart:list) :

    latest_close = float(candlechart[-1])
    prev_close = float(candlechart[-2])
    #print("latest price : ", latest_close)
    ltp_cross = "-"
    ema_cross_ema = "-"

    ema_5p = talib.EMA(candlechart, timeperiod=5)
    ema_10p = talib.EMA(candlechart, timeperiod=10)
    ema_20p = talib.EMA(candlechart, timeperiod=21)
    ema_50p = talib.EMA(candlechart, timeperiod=50)
    ema_200p = talib.EMA(candlechart, timeperiod=200)

    if (latest_close > ema_5p[-1] and prev_close < ema_5p[-2]) :
        ltp_cross = "LTP up 5p"
    if (latest_close > float(ema_10p[-1]) and prev_close < ema_10p[-2]) :
        ltp_cross = "LTP up 10p"
    if (latest_close > ema_20p[-1] and prev_close < ema_20p[-2]) :
        ltp_cross = "LTP up 20p"
    if (latest_close > ema_50p[-1] and prev_close < ema_50p[-2]) :
        ltp_cross = "LTP up 50p"
    if (latest_close > ema_200p[-1] and prev_close < ema_200p[-2]) :
        ltp_cross = "LTP up 200p"

    if (latest_close < ema_5p[-1] and prev_close > ema_5p[-2]) :
        ltp_cross = "LTP down 5p"
    if (latest_close < ema_10p[-1] and prev_close > ema_10p[-2]) :
        ltp_cross = "LTP down 10p"
    if (latest_close < ema_20p[-1] and prev_close > ema_20p[-2]) :
        ltp_cross = "LTP down 20p"
    if (latest_close < ema_50p[-1] and prev_close > ema_50p[-2]) :
        ltp_cross = "LTP down 50p"
    if (latest_close < ema_200p[-1] and prev_close > ema_200p[-2]) :
        ltp_cross = "LTP down 200p"

    if (ema_5p[-1] > ema_10p[-1] and ema_5p[-2] < ema_10p[-2]) :
        ema_cross_ema = "5p up 10p"
    if (ema_5p[-1] > ema_20p[-1] and ema_5p[-2] < ema_20p[-2]) :
        ema_cross_ema = "5p up 20p"
    if (ema_5p[-1] > ema_50p[-1] and ema_5p[-2] < ema_50p[-2]) :
        ema_cross_ema = "5p up 50p"
    if (ema_5p[-1] > ema_200p[-1] and ema_5p[-2] < ema_200p[-2]) :
        ema_cross_ema = "5p up 200p"

    if (ema_5p[-1] < ema_10p[-1] and ema_5p[-2] > ema_10p[-2]) :
        ema_cross_ema = "5p down 10p"
    if (ema_5p[-1] < ema_20p[-1] and ema_5p[-2] > ema_20p[-2]) :
        ema_cross_ema = "5p down 20p"
    if (ema_5p[-1] < ema_50p[-1] and ema_5p[-2] > ema_50p[-2]) :
        ema_cross_ema = "5p down 50p"
    if (ema_5p[-1] < ema_200p[-1] and ema_5p[-2] > ema_200p[-2]) :
        ema_cross_ema = "5p down 200p"

    return (round(ema_5p[-1],2), round(ema_10p[-1],2), round(ema_20p[-1],2), round(ema_50p[-1],2), round(ema_200p[-1],2), ltp_cross, ema_cross_ema)

# ------------- End of ema_crossed() ---------------------------

def RSI_indicator(barchart:list):
    RSI : list
    RSI_ma : list
    weekly_RSI_lst : list
    RSI_change = "-"
    RSI_ma_cross = "-"

    price_change = barchart[-2] - barchart[-1]

    RSI = talib.RSI(barchart, timeperiod = 14)
    RSI_ma = talib.EMA(RSI, timeperiod = 28)

    if((RSI[-2] < RSI[-1]) and price_change):
        RSI_change = "RSI up"
    if ((RSI[-2] > RSI[-1]) and price_change):
        RSI_change = "RSI down"

    for i in range(1, 21):
        if ((RSI[-i] > RSI_ma[-i]) and RSI[-1-i] < RSI_ma[-1-i]):
            RSI_ma_cross = str(i) + "RSI up MA"
            break
        if ((RSI[-i] < RSI_ma[-i]) and RSI[-1-i] > RSI_ma[-1-i]):
            RSI_ma_cross = str(i) + "RSI down MA"
            break

    return(RSI[-1], RSI_change, RSI_ma_cross)
    #print(RSI[-1], " - ", RSI_ma[-1])
    #print(RSI_ma_cross, " - ", RSI_change)

#--------------------- End of RSI_indicator  ---------------------------

def BB_touch_bar(barchart:list):

    barchart_df = pd.DataFrame(barchart)
    barchart_df_series = pd.Series(barchart_df['close'])
    barchart_df_series_numpy = barchart_df_series.to_numpy()

    bb_h, bb_m, bb_l = talib.BBANDS(barchart_df_series_numpy, timeperiod=21)

    ltp_bb_m = ""
    if barchart_df['close'].iloc[-1] > bb_m[-1] :
        ltp_bb_m = "LTP > BB_M"
    else:
        ltp_bb_m = "LTP < BB_M"

    bb_touch_indication = "-"
    bb_touch_bar_h = "-"
    bb_touch_bar_l = "-"
    l_bb_h = round(bb_h[-1], 2)
    l_bb_l = round(bb_l[-1], 2)

    for i in range(1, 8) :
        latest_bar_h = barchart_df['high'].iloc[0-i]
        latest_bar_l = barchart_df['low'].iloc[0-i]

        if (latest_bar_l < bb_l[0-i]):
            bb_touch_indication = str(i) + "LTP down BB;" + ltp_bb_m
            #bb_touch_bar_h = round(barchart_df['high'].iloc[0-i],2)
            #bb_touch_bar_l = round(barchart_df['low'].iloc[0-i],2)
            break
        if (latest_bar_h > bb_h[0-i]):
            bb_touch_indication = str(i) + "LTP up BB;" + ltp_bb_m
            #bb_touch_bar_h = round(barchart_df['high'].iloc[0-i],2)
            #bb_touch_bar_l = round(barchart_df['low'].iloc[0-i],2)
            break

    #return(str(bb_touch_bar_h), str(bb_touch_bar_l), bb_touch_indication)
    return(str(l_bb_h), str(l_bb_l), bb_touch_indication)

#-------------------- End of BB_touch_bar ------------------------------

def indicators(RSI_change:str, RSI_ma_cross:str, inbar_i:str, engulf_i:str, LTP_ema_i:str, ema_ema_i:str):
    sell_i = 0
    buy_i = 0

    if str(inbar_i).__contains__("up"):
        buy_i = buy_i + 1
    if str(engulf_i).__contains__("up"):
        buy_i = buy_i + 1
    if str(LTP_ema_i).__contains__("up"):
        buy_i = buy_i + 1
    if str(ema_ema_i).__contains__("up"):
        buy_i = buy_i + 1
    #if str(RSI_ma_cross).__contains__("up"):
    #    buy_i = buy_i + 1

    if str(inbar_i).__contains__("down"):
        sell_i = sell_i + 1
    if str(engulf_i).__contains__("down"):
        sell_i = sell_i + 1
    if str(LTP_ema_i).__contains__("down"):
        sell_i = sell_i + 1
    if str(ema_ema_i).__contains__("down"):
        sell_i = sell_i + 1
    #if str(RSI_ma_cross).__contains__("down"):
    #    sell_i = sell_i + 1

    buy_str = "-"
    sell_str = "-"

    if buy_i > 0 :
        buy_str = str(buy_i) + "Buy"
    if sell_i > 0 :
        sell_str = str(sell_i) + "Sell"

    return (buy_str, sell_str)

# End of indicators() =============

def RSI_divergence(chart_numpy:list):
    RSI = talib.RSI(chart_numpy, timeperiod=14)

    RSI_high = ()
    price_at_high = ()
    for i in range(2, 35) :
        if (RSI[-i] > RSI[-i-1]) and (RSI[-i] > RSI[-i+1]) :
            RSI_high = RSI_high + RSI[i]
            price_at_high = price_at_high + chart_numpy[i]

# End of RSI_divergence

def fibonacci_levels(chart_df:list):
    # 0, 0.236, 0.382, 0.5, 0.618, 0.786, 1, 1.618, 2.618, 3.618, 4.236
    # if retraced below 0.618, trend has been weakened
    # if retraced between 0.236 and 0.382, trend is still very strong
    lvl_h = 0.0
    lvl_l = 0.0

    lvl_h = max(chart_df['high'])
    h_time = chart_df[chart_df['high'] == lvl_h]['timestamp'].iloc[-1]
    lvl_l = min(chart_df['low'])
    l_time = chart_df[chart_df['low'] == lvl_l]['timestamp'].iloc[-1]

    print("Indication # Fibonacci level # l_time=", l_time, " : h_time=", h_time, "timediff=", (l_time - h_time))

    trend="-"
    if l_time > h_time:
        trend = "down"
    if l_time < h_time:
        trend = "up"

    lvl_gap = lvl_h - lvl_l

    #fib_ratio = (0, 0.236, 0.382, 0.5, 0.618, 0.786, 1, 1.618, 2.618, 3.618, 4.236)
    fib_ratio_retracement = (0, 0.236, 0.382, 0.5, 0.618, 0.786, 1)
    fib_ratio_target = (1.618, 2.618, 3.618, 4.236)

    fib_retracement = ()
    fib_target = ()

    if trend == "down" :
        fib_retracement = [lvl_l+x*lvl_gap for x in fib_ratio_retracement]
        fib_target = [lvl_h-x*lvl_gap for x in fib_ratio_target]
    if trend == "up" :
        fib_retracement = [lvl_h-x*lvl_gap for x in fib_ratio_retracement]
        fib_target = [lvl_l+x*lvl_gap for x in fib_ratio_target]

    fib_retracement = [round(x,2) for x in fib_retracement]
    fib_target = [round(x,2) for x in fib_target]
    #print("Indication # fibonacci_levels # : ", fib_retracement, fib_target)

    return (trend, fib_retracement, fib_target)

def CPR_levels(barchart:list) :
    chart_df = pd.DataFrame(barchart)
    prev_CPR_center = (chart_df["high"].iloc[-2] + chart_df["low"].iloc[-2] + chart_df["close"].iloc[-2]) / 3
    prev_CPR_bottom = (chart_df["high"].iloc[-2] + chart_df["low"].iloc[-2]) / 2
    prev_CPR_top = 2 * prev_CPR_center - prev_CPR_bottom
    prev_CPR_lvl_percent = (abs(prev_CPR_top - prev_CPR_bottom) / prev_CPR_center) * 100
    prev_CPR_ret_str = str(round(prev_CPR_top, 2)) + " - " + str(round(prev_CPR_bottom, 2)) + " : " + str(round(prev_CPR_lvl_percent, 2)) + "%"

    cur_CPR_center = (chart_df["high"].iloc[-1] + chart_df["low"].iloc[-1] + chart_df["close"].iloc[-1]) / 3
    cur_CPR_bottom = (chart_df["high"].iloc[-1] + chart_df["low"].iloc[-1]) / 2
    cur_CPR_top = 2 * cur_CPR_center - cur_CPR_bottom
    cur_CPR_lvl_percent = (abs(cur_CPR_top - cur_CPR_bottom) / cur_CPR_center) * 100
    cur_CPR_ret_str = str(round(cur_CPR_top, 2)) + " - " + str(round(cur_CPR_bottom, 2)) + " : " + str(round(cur_CPR_lvl_percent, 2)) + "%"

    return (prev_CPR_ret_str, cur_CPR_ret_str)

def find_support(price_data:list):

    all_price_lst = price_data[['open','high','low','close']].values.tolist()
    all_prc = [round(prc) for item in all_price_lst for prc in item]
    all_prc.sort()

    def range_fix(prc_lst:list):
        i = 1
        while i < (len(prc_lst) - 2):
            diff1 = prc_lst[i] - prc_lst[i - 1]
            diff2 = prc_lst[i + 1] - prc_lst[i]

            if diff1 / prc_lst[i] < 0.006:
                prc_lst[i - 1] = prc_lst[i]
            if diff2 / all_prc[i] < 0.006:
                prc_lst[i - 1] = prc_lst[i + 1]
                prc_lst[i] = prc_lst[i + 1]
            i = i + 1
        return prc_lst

    all_prc = range_fix(all_prc)

    round_prc = [round(num) for num in all_prc]
    imp_prices = pd.DataFrame(round_prc)
    support_list = imp_prices.value_counts().sort_values().tail(40)
    supp_dict = {}
    support_list.to_dict()

    final_dict = {}
    i=1
    while i < (len(support_list.values)-1) :
        key1 = support_list.keys()[i-1][0]
        key2 = support_list.keys()[i][0]
        diff = key2-key1

        if diff/key2 < 0.006 :
            value_sum = support_list.values[i-1] + support_list.values[i]
            final_dict.update({key1:value_sum})
        i = i+1

    #print("\nPrice Dictionary : \n", supp_dict)
    return final_dict


'''
import Biman_Dhan_API_Calls as API_calls
import datetime
def test():
    conn = API_calls.conn_object()
    currenttime = datetime.datetime.now()
    to_date = currenttime.strftime("%Y-%m-%d")

    chart = conn.intraday_minute_data("55621", "NSE_FNO", "OPTIDX", "2025-02-23", to_date, 5)
    chart_df = pd.DataFrame(chart['data'])
    trend, fib_retrace, fib_trgt = fibonacci_levels(chart_df[-50:])
    print("Indication # test # : ", trend, fib_retrace, fib_trgt)

test()
'''

