import time
import datetime
from datetime import timedelta
import talib as ta
import pandas as pd
import xlwings
import dhanhq
from bottle import delete
from dhanhq import DhanContext
from Stock_List import *

import warnings

warnings.filterwarnings("ignore", category=FutureWarning)
'''
1. This is to find out which day stock price moved more than 2%(open to close) or -2%.
2. What are the previous day conditions - last 3 days move, RSI_MA cross, EMA Cross, Volume change, ROC
'''

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMjQyMjA4LCJpYXQiOjE3NjExNTU4MDgsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.NNuT9FVT0K-nGgxHp9UsiAsPf1A3-0wlBhz05EzcEjRaihVrKcjmqU7IKbPlpGUsQYMJhXJOSGZxjk5fst9Ajg'
token_id = Dhan_access.token_id

class Initial:
    today = datetime.datetime.now()
    weeknum = today.weekday()
    daydiff = 3 if weeknum < 1 else 1
    predayfor5min = (today - timedelta(days=daydiff)).strftime("%Y-%m-%d")
    start_day = today - timedelta(days=1150)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        con_obj = dhanhq.dhanhq(dhan_context)
    except Exception as e:
        print("Morning Trade # conn_object #", e)
# End of Initial Class


def data_from_dhan(symbol:str, interval:str):
    data_yf = {}
    sec_id = ""
    symbol_name = ""
    segment = ""
    inst = ""

    if symbol in all_indexs_yf_dhan.keys():
        segment = "IDX_I"
        inst = "INDEX"
        sec_id = all_indexs_yf_dhan[symbol][-1]
    else:
        segment = "NSE_EQ"
        inst = "EQUITY"
        if symbol in NIFTY_500_Dhan.keys():
            sec_id = NIFTY_500_Dhan[symbol]
        else:
            print(f"No data found for {symbol}")
            return data_yf

    while True:
        #data_dhan = Initial.con_obj.intraday_minute_data(sec_id, segment, inst, start_date, Initial.end_str, interval)
        if interval == '1d' :
            data_dhan = Initial.con_obj.historical_daily_data(sec_id, segment, inst, Initial.start_str, Initial.end_str)
        if interval == '5m' :
            data_dhan = Initial.con_obj.intraday_minute_data(sec_id, segment, inst, Initial.predayfor5min, Initial.end_str, 5)
        # print(symbol,"->", data_dhan)
        if data_dhan.get('status') == 'success':
            return data_dhan['data']
        elif (data_dhan['remarks']['error_type'] == 'Invalid_Authentication'):
            print(f'Pattern_Dhan # Dhan API link has expired - get new Token_id')
            exit()
        elif (data_dhan['remarks']['error_type'] == 'Input_Exception'):
            break
        else:
            #print(f'Pattern_Dhan # Retrying getting data for {symbol}, {sec_id} -> {data_dhan['remarks']['error_type']}...')
            print(".", end="")
            time.sleep(0.8)
    return data_yf
# End of data_from_dhan(symbol)

def indicator_crs(ema5:list, ema11:list, ema21:list, pos:int):
    ema_cross = "-"
    if (ema5[pos-1] > ema11[pos-1] and ema5[pos-2] < ema11[pos-2]):
        ema_cross = "5p up 11p"
    if (ema5[pos-1] > ema21[pos-1] and ema5[pos-2] < ema21[pos-2]):
        ema_cross = "5p up 21p"
    if (ema5[pos-1] < ema11[pos-1] and ema5[pos-2] > ema11[pos-2]):
        ema_cross = "5p down 11p"
    if (ema5[pos-1] < ema21[pos-1] and ema5[pos-2] > ema21[pos-2]):
        ema_cross = "5p down 21p"

    return ema_cross
# End of indicators(closes_np:list, pos:int)

def price_position(data:dict, pos:int):
    day_open = data['open'][pos]
    pre_day_open = data['open'][pos-1]
    pre_day_high = data['high'][pos-1]
    pre_day_low = data['low'][pos-1]
    pre_day_close = data['close'][pos-1]

    gap_perc = round((day_open - pre_day_close) / day_open * 100,2)
    gap = f'Gap up: {gap_perc}' if gap_perc > 0 else "Pre-Close=Open"
    gap = f'Gap down: {gap_perc}' if gap_perc < 0 else gap

    if day_open > pre_day_high :
        prc_pos = "Above High"
    elif day_open < pre_day_high and day_open > max(pre_day_open, pre_day_close) :
        prc_pos = "Above Body"
    elif day_open > pre_day_low and day_open < min(pre_day_open, pre_day_close) :
        prc_pos = "Below Body"
    elif day_open < pre_day_low :
        prc_pos = "Below Low"
    else :
        prc_pos = "Within Body"

    #delete data, pos
    return gap, prc_pos

# End of price_position(data:dict, pos:int)


def stock_move_more_3perc():
    start_time = datetime.datetime.now()
    filename = f"D:/Trade/Algo-Trade/CodeBase/Stocks_Indicators_3perc_Move.xlsx"
    wb_c = xlwings.Book()
    wb_c.save(filename)
    wb_c.close()
    wb = xlwings.Book(filename)
    ws = wb.sheets['Sheet1']
    ws.range(f"A{1}:M{1}").value = ['Symbol', 'Date', 'Day Move', 'Open=High=Low', 'Gap up/down', 'Day Open Position', 'Pre-Candle',
                                    'Open Vs BB', 'Pre 3day Move', 'Pre EMA', 'Pre EMA Cross', 'Pre RSI MA Cross', 'Volume Cross', 'Pre 3Day ROC']

    i = 2
    stocklist = NIFTY_500_Dhan.keys()
    for stock in stocklist:
        data_dhan = data_from_dhan(stock, '1d')
        if len(data_dhan.keys()) < 1:
            continue

        bb_h, bb_m, bb_l = [], [], []
        ema5, ema11, ema21 = [], [], []
        roc10, roc21, roc45 = [], [], []

        opens, highs, lows, volumes = data_dhan['open'], data_dhan['high'], data_dhan['low'], data_dhan['volume']
        close_np = pd.Series(data_dhan['close']).to_numpy()
        volume_np = pd.Series(data_dhan['volume']).to_numpy()
        l = len(close_np) -1

        for day in range(22, l):
            day_close, day_open = data_dhan['close'][day], data_dhan['open'][day]
            day_change_perc = round((day_close - day_open)/day_open * 100, 2)
            if day_change_perc <3 and day_change_perc>-3 :
                continue

            open_high_low = f'Open=High' if (opens[day] == highs[day]) or (opens[day] == highs[day]*0.9998) else "-"
            open_high_low = f'Open=Low' if (opens[day] == lows[day]) or (opens[day] == lows[day]*0.9998) else open_high_low
            which_date = (datetime.datetime.fromtimestamp(data_dhan['timestamp'][day])).strftime("%Y-%m-%d")
            gap, open_pos = price_position(data_dhan, day)

            row_to_insert = []
            row_to_insert = row_to_insert + [stock, which_date, day_change_perc, open_high_low, gap, open_pos]

            if len(bb_h) < 1 :
                bb_h, bb_m, bb_l = ta.BBANDS(close_np, timeperiod=21)
                ema5 = ta.EMA(close_np, timeperiod=5)
                ema11 = ta.EMA(close_np, timeperiod=11)
                ema21 = bb_m
                roc10 = ta.ROC(close_np, timeperiod=10)
                roc21 = ta.ROC(close_np, timeperiod=21)
                roc45 = ta.ROC(close_np, timeperiod=45)
                volume_ma = ta.EMA(volume_np, timeperiod=14)
                rsi_14 = ta.RSI(close_np, timeperiod=14)
                rsi14_ma = ta.EMA(rsi_14, timeperiod=14)

            pre1day_chg = round((data_dhan['close'][day-1] - data_dhan['open'][day-1])/data_dhan['close'][day-1] * 100,2)
            pre2day_chg = round((data_dhan['close'][day-2] - data_dhan['open'][day-2])/data_dhan['close'][day-2] * 100,2)
            pre3day_chg = round((data_dhan['close'][day-3] - data_dhan['open'][day-3])/data_dhan['close'][day-3] * 100,2)
            threedaychg_str = f'3D:{pre3day_chg}; 2D:{pre2day_chg}; 1D:{pre1day_chg}'
            pre_candle = "Pre-Candle Green" if pre1day_chg > 0.02 else "Indecisive"
            pre_candle = "Pre-Candle Red" if pre1day_chg < -0.02 else pre_candle

            open_bb = f'Opened above BB_H' if day_open>bb_h[day-1] else "-"
            open_bb = f'Opened below BB_L' if day_open<bb_l[day-1] else open_bb
            row_to_insert = row_to_insert + [pre_candle, open_bb]

            ema_cross = indicator_crs(ema5, ema11, ema21, day)
            ema_str = f'5_EMA:{round(ema5[day-1],2)}; 11_EMA:{round(ema11[day-1],2)}; 21_EMA:{round(ema21[day-1],2)}'
            rsi_crs = "RSI up ma" if rsi_14[day-1] > rsi14_ma[day-1] and rsi_14[day-2] < rsi14_ma[day-2] else "-"
            rsi_crs = "RSI up ma" if rsi_14[day-2] > rsi14_ma[day-2] and rsi_14[day-3] < rsi14_ma[day-3] else rsi_crs
            rsi_crs = "RSI down ma" if rsi_14[day-1] < rsi14_ma[day-1] and rsi_14[day-2] > rsi14_ma[day-2] else rsi_crs
            rsi_crs = "RSI down ma" if rsi_14[day-2] < rsi14_ma[day-2] and rsi_14[day-3] > rsi14_ma[day-3] else rsi_crs
            roc_cross = indicator_crs(roc10, roc21, roc45, day)
            vol_crs = "Volume up MA" if volumes[day-1] > volume_ma[day-1] and volumes[day-2] < volume_ma[day-2] else "-"
            vol_crs = "Volume down MA" if volumes[day-1] < volume_ma[day-1] and volumes[day-2] > volume_ma[day-2] else vol_crs

            row_to_insert = row_to_insert + [threedaychg_str, ema_str, ema_cross, rsi_crs, vol_crs, roc_cross]

            ws.range(f"A{i}:P{i}").value = row_to_insert
            print(".", end="")
            i = i + 1
            if i % 250 == 0:
                print("\n")

    wb.save()
    wb.close()
    print("Time Difference : ", datetime.datetime.now() - start_time)

stock_move_more_3perc()