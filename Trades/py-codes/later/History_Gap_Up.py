import time
import datetime
from datetime import timedelta
import talib as ta
import pandas as pd
import xlwings
import dhanhq
from dhanhq import DhanContext
from Stock_List import *

import warnings

warnings.filterwarnings("ignore", category=FutureWarning)
'''
1. This is to find out when any stock opened gap up on the next day.
2. find out the previous day indicators or conditions why did those opened gap up on the next day.
Indicators to be considered :
    a) Previous day candle type - Big Green/Big Red/Small Green/Small Red/Doji
    b) Previous day EMA21, 31. Consider crossing EMA5 moving over EMA21,31 or vice versa.
    b) Previous day Bollinger Bands - whether it was near to BB_H or BB_L or in between
    c) Previous day RSI value - whether it was above 70 or below 30 or in between
    d) Previous day ROC value - whether it was above 5 or below -5 or in between
'''

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMjQyMjA4LCJpYXQiOjE3NjExNTU4MDgsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.NNuT9FVT0K-nGgxHp9UsiAsPf1A3-0wlBhz05EzcEjRaihVrKcjmqU7IKbPlpGUsQYMJhXJOSGZxjk5fst9Ajg'
token_id = Dhan_access.token_id

class Initial:
    today = datetime.datetime.now()
    weeknum = today.weekday()
    daydiff = 3 if weeknum < 1 else 1
    predayfor5min = (today - timedelta(days=daydiff)).strftime("%Y-%m-%d")
    start_day = today - timedelta(days=800)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        #dhan_context = dhanhq.DhanFeed.connect()
        con_obj = dhanhq.dhanhq(dhan_context)
    except Exception as e:
        print("Morning Trade # conn_object #", e)
# End of Initial Class

def data_from_dhan(symbol:str):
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
        data_dhan = Initial.con_obj.historical_daily_data(sec_id, segment, inst, Initial.start_str, Initial.end_str)
        #data_dhan = Initial.con_obj.intraday_minute_data(sec_id, segment, inst, Initial.predayfor5min, Initial.end_str, 5) if interval == '5m' else {}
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

def ashol_func():
    start_time = datetime.datetime.now()
    filename = f"D:/Trade/Algo-Trade/CodeBase/Stocks_Gap_Up_Down.xlsx"
    wb_c = xlwings.Book()
    wb_c.save(filename)
    wb_c.close()
    wb = xlwings.Book(filename)
    ws = wb.sheets['Sheet1']
    # [Symbol, Date, Day, Gap Up/down, Gap %, -3D Chng %, -2D Chng %, -1D Chng %, Day Chng %, Pre-Close-High, Pre-day BB, Pre Volume-MA, EMA Cross, RSI MA Cross, ROC]
    ws.range(f"A{1}:U{1}").value = ['Symbol', 'Date', 'Day', 'Gap Up/Down', 'Gap %', 'Pre Candle', 'Pre Wick %', 'Pre-day BB', 'Pre Volume cross', 'Price EMA Cross',
                                    'EMA5 cross EMA11', 'EMA5 cross EMA21', 'Pre RSI MA Cross', 'ROC10 cross ROC21', 'ROC21 cross ROC45',
                                    '-3D Change %', '-2D Change %', '-1D Change %', 'Day Change %']
    ws.range(f"A{1}:U{1}").font.bold = True
    ws.range(f"A{1}:U{1}").color = (173, 216, 230)

    i=2

    #stock_list = ['SBIN', 'RELIANCE']
    stock_list = NIFTY_500_Dhan.keys()

    for stock in stock_list :
        data_dhan = data_from_dhan(stock)
        if data_dhan == {} :
            continue

        bb_h, bb_m, bb_l = [], [], []
        ema5, ema11, ema21 = [], [], []
        roc10, roc21, roc45 = [], [], []
        rsi14, rsi_ma = [], []

        opens, highs, lows, volumes = data_dhan['open'], data_dhan['high'], data_dhan['low'], data_dhan['volume']
        close_np = pd.Series(data_dhan['close']).to_numpy()
        volume_np = pd.Series(data_dhan['volume']).to_numpy()

        l = len(close_np) -1
        for day in range(22, l):
            pre_close, day_open = data_dhan['close'][day-1], data_dhan['open'][day]
            gap_perc = round((day_open - pre_close)/pre_close * 100, 2)
            gap = 'Gap Up' if gap_perc >0 else 'Gap Down'

            if gap_perc <2 and gap_perc>-2 :
                continue

            kon_din_bar = (datetime.datetime.fromtimestamp(data_dhan['timestamp'][day])).strftime("%Y-%m-%d;%a").upper()
            which_date = kon_din_bar.split(";")[0]
            kon_bar = kon_din_bar.split(";")[1].strip()
            #which_date = (datetime.datetime.fromtimestamp(data_dhan['timestamp'][day])).strftime("%Y-%m-%d")
            #kon_bar = (datetime.datetime.fromtimestamp(data_dhan['timestamp'][day])).strftime('%a').upper()

            threedayperc = round((data_dhan['close'][day-3] - data_dhan['open'][day-3])/data_dhan['close'][day-3] * 100,2)
            twodayperc = round((data_dhan['close'][day-2] - data_dhan['open'][day-2])/data_dhan['close'][day-2] * 100,2)
            onedayperc = round((data_dhan['close'][day-1] - data_dhan['open'][day-1])/data_dhan['close'][day-1] * 100,2)
            day_change_perc = round((data_dhan['close'][day] - data_dhan['open'][day])/data_dhan['open'][day] * 100,2)

            wick_perc = 0.0
            wick = "-"
            if onedayperc > 0 :
                candle_color = "Green"
                wick_perc = round((data_dhan['high'][day-1] - data_dhan['close'][day-1])/data_dhan['close'][day-1] * 100,2)
            elif onedayperc < 0 :
                candle_color = "Red"
                wick_perc = round((data_dhan['low'][day-1] - data_dhan['close'][day-1])/data_dhan['close'][day-1] * 100,2)
            else :
                candle_color = "Doji"
                wick_perc = round((data_dhan['high'][day - 1] - data_dhan['close'][day - 1]) / data_dhan['close'][day - 1] * 100, 2)

            #[Symbol, Date, Day, Gap Up/down, Gap %, Pre-Close-High, Pre Volume-MA, Pre-day BB, EMA Cross, RSI MA Cross, ROC, -3D Chng %, -2D Chng %, -1D Chng %, Day Chng %]
            row_to_insert1 = []
            row_to_insert1 = row_to_insert1 + [stock, which_date, kon_bar, gap, gap_perc, candle_color, wick_perc]
            ws.range(f"A{i}:G{i}").value = row_to_insert1

            if len(bb_h) < 21 :
                bb_h, bb_m, bb_l = ta.BBANDS(close_np, timeperiod=21)
                ema5 = ta.EMA(close_np, timeperiod=5)
                ema11 = ta.EMA(close_np, timeperiod=11)
                ema21 = ta.EMA(close_np, timeperiod=21)
                vol_ema21 = ta.EMA(volume_np, timeperiod=21)
                roc10 = ta.ROC(close_np, timeperiod=10)
                roc21 = ta.ROC(close_np, timeperiod=21)
                roc45 = ta.ROC(close_np, timeperiod=45)
                rsi14 = ta.RSI(close_np, timeperiod=14)
                rsi_ma = ta.SMA(rsi14, timeperiod=14)

            vol_perc = round((vol_ema21[day-1] - volume_np[day-1]) / vol_ema21[day-1] * 100,2)
            vol_cross = f"Volume above MA; {vol_perc}" if volume_np[day-1] > vol_ema21[day-1] else "-"
            price_cross_ema21 = f"Price above EMA-21" if pre_close > ema21[day-1] and close_np[day-2] < ema21[day-2] else "-"
            ema_cross5 = "EMA5 crossed EMA11" if ema5[day-2] < ema11[day-2] and ema5[day-1] > ema11[day-1] else "-"
            ema_cross11 = "EMA5 crossed EMA21" if ema5[day-2] < ema21[day-2] and ema5[day-1] > ema21[day-1] else "-"
            rsi_ma_cross = "RSI14 crossed RSI_MA" if rsi14[day-2] < rsi_ma[day-2] and rsi14[day-1] > rsi_ma[day-1] else "-"
            roc_cross10 = "ROC10 crossed ROC21" if roc10[day-2] < roc21[day-2] and roc10[day-1] > roc21[day-1] else "-"
            roc_cross21 = "ROC21 crossed ROC45" if roc21[day-2] < roc45[day-2] and roc21[day-1] > roc45[day-1] else "-"

            bb_str = "Pre Close above BB_H" if pre_close > bb_h[day-1] else "Pre Close below BB_L" if pre_close < bb_l[day-1] else "-"
            bb_str = "Pre Close near BB_H" if (bb_h[day-1] - pre_close) < (pre_close - ema21[day-1]) else "Pre Close Near above EMA21" if pre_close > ema21[day-1] else bb_str
            bb_str = "Pre Close near BB_L" if (pre_close - bb_l[day-1]) < (ema21[day-1] - pre_close) else "Pre Close Near below EMA21" if pre_close < ema21[day-1] else bb_str


            #[Symbol, Date, Day, Gap Up/down, Gap %, Pre-Close-High, Pre Volume-MA, Pre-day BB, EMA Cross, RSI MA Cross, ROC, -3D Chng %, -2D Chng %, -1D Chng %, Day Chng %]
            row_to_insert = []
            row_to_insert = row_to_insert + [bb_str, vol_cross, price_cross_ema21, ema_cross5, ema_cross11, rsi_ma_cross]
            row_to_insert = row_to_insert + [roc_cross10, roc_cross21, threedayperc, twodayperc, onedayperc, day_change_perc]

            ws.range(f"H{i}:U{i}").value = row_to_insert
            i= i+1

    ws.autofit()
    wb.save()
    #wb.close()
    print("Time Difference : ", datetime.datetime.now() - start_time)
ashol_func()
