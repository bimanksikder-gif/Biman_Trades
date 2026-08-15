import time
import datetime
from datetime import timedelta, date
import talib as ta
import pandas as pd
import Indication
import xlwings
import dhanhq
from dhanhq import DhanContext
from Stock_List import *

import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
'''
This is to find out if a stock is opened above BB_H or below BB_L then how much did price move HIGH/LOW on that day.
Consider all the indicators of previous day, not on the same day. Same-day indicators are generated after the market close, not at the beginning of the market. 
Total stocks to find 500.
Time period to find 600 days.

Put that data in an excel sheet.
'''

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMjQyMjA4LCJpYXQiOjE3NjExNTU4MDgsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.NNuT9FVT0K-nGgxHp9UsiAsPf1A3-0wlBhz05EzcEjRaihVrKcjmqU7IKbPlpGUsQYMJhXJOSGZxjk5fst9Ajg'
token_id = Dhan_access.token_id

class Initial:
    today = datetime.datetime.now()
    start_day = today - timedelta(days=800)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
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

def stocks_indicators():
    start_time = datetime.datetime.now()
    filename = f"D:/Trade/Algo-Trade/CodeBase/BB_Cross_Open.xlsx"
    wb_c = xlwings.Book()
    #wb_c.save("D:/Trade/Algo-Trade/CodeBase/Stocks_Indicators_" + Initial.end_str + ".xlsx")
    wb_c.save(filename)
    wb_c.close()
    #wb = xlwings.Book("D:/Trade/Algo-Trade/CodeBase/Stocks_Indicators_" + Initial.end_str + ".xlsx")
    wb = xlwings.Book(filename)
    ws = wb.sheets['Sheet1']
    ws.range(f"A{1}:P{1}").value = ['Symbol', 'Date', 'BB_H', 'BB_L', 'Open above BB %', 'Open below BB %', 'Move till High%', 'Move till Low %', 'Success',
                                    'Open-High-Low', 'RSI_21', 'RSI_21 EMA', 'EMA5', 'EMA15', 'EMA45', 'ROC10', 'ROC21', 'ROC45']

    i = 2
    #all_stocks = biman_dhan + biman_dhan + monisha_dhan + monisha_kite
    #uniq_stocks = list(set(all_stocks))
    #stocklist = [item.split(".")[0] for item in uniq_stocks]
    stocklist = NIFTY_500_Dhan.keys()

    for stock_key in stocklist:
        data_1d = data_from_dhan(stock_key)

        if len(data_1d) == 0:
            print(f'Data not found for {stock_key}')
            continue

        #data_1d['timestamp'] = pd.to_datetime(data_1d['timestamp'], unit='s', origin='unix', utc=True).dt.tz_convert('Asia/Kolkata')  # this works fine

        data_1d_numpy = pd.Series(data_1d['close']).to_numpy()
        bb_h, bb_m, bb_l = ta.BBANDS(data_1d_numpy, timeperiod=21)
        rsi21 = []
        ema5, ema15, ema45 =[], [], []
        roc10, ro21, roc45=[], [], []

        for day in range (22, len(data_1d_numpy)):
            open_prc = data_1d['open'][day]
            pre_day_bb_h = bb_h[day-1]
            pre_day_bb_l = bb_l[day-1]

            if open_prc <= pre_day_bb_h and open_prc >= pre_day_bb_l:
                continue

            #which_date =  data_1d['timestamp'][day].strftime("%Y-%m-%d")
            which_date =  (datetime.datetime.fromtimestamp(data_1d['timestamp'][day])).strftime("%Y-%m-%d")
            open_percnt_h = 0.0
            open_percnt_l = 0.0
            success = "-"
            high_move_prcnt = round((data_1d['high'][day] - open_prc) / open_prc * 100, 2)
            low_move_prcnt = round((open_prc - data_1d['low'][day]) / open_prc * 100, 2)

            open_high_low = "-"

            if open_prc > pre_day_bb_h :
                open_percnt_h = round((open_prc - pre_day_bb_h)/pre_day_bb_l * 100,2)
                if open_prc == data_1d['high'][day] or  (data_1d['high'][day] - open_prc) < 0.9995 :    # If high-open % is less than 0.05%
                    open_high_low = "Open=High"
                if low_move_prcnt > 1.2 and high_move_prcnt < 0.8 :
                    success = "Success"
            if open_prc < pre_day_bb_l :
                open_percnt_l = round((open_prc - pre_day_bb_l)/pre_day_bb_l * 100,2)
                if open_prc == data_1d['low'][day] or  (open_prc - data_1d['low'][day]) < 0.9995 :    # If open-low % is less than 0.05%
                    open_high_low = "Open=Low"
                if high_move_prcnt > 1.2 and low_move_prcnt < 0.8 :
                    success = "Success"

            if len(ema15) ==0:
                rsi21 = ta.RSI(data_1d_numpy, timeperiod=21)
                rsi_ma = ta.EMA(rsi21, timeperiod=21)
                ema5 = ta.EMA(data_1d_numpy, timeperiod=5)
                ema15 = ta.EMA(data_1d_numpy, timeperiod=15)
                ema45 = ta.EMA(data_1d_numpy, timeperiod=45)
                roc10 = ta.ROC(data_1d_numpy, timeperiod=10)
                roc21 = ta.ROC(data_1d_numpy, timeperiod=21)
                roc45 = ta.ROC(data_1d_numpy, timeperiod=45)

            ema5_r, ema15_r, ema45_r = round(ema5[day-1],2), round(ema15[day-1],2), round(ema45[day-1],2)
            rsi21_r = round(rsi21[day-1], 2)
            rsi_ma_r = round(rsi_ma[day-1], 2)
            roc10_r, roc21_r, roc45_r = round(roc10[day-1], 2), round(roc21[day-1], 2), round(roc45[day-1], 2)
            # ['Symbol', 'Date', 'BB_H', 'BB_L', 'Open above BB %', 'Open below BB %', 'Move till High%', 'Move till Low %', 'Success',
            #                                     'RSI_21', 'EMA5', 'EMA15', 'EMA45', 'ROC10', 'ROC21', 'ROC45']
            row_to_insert = [stock_key, which_date, pre_day_bb_h, pre_day_bb_l, open_percnt_h, open_percnt_l,
                             high_move_prcnt, low_move_prcnt, success, open_high_low, rsi21_r, rsi_ma_r, ema5_r, ema15_r, ema45_r,
                             roc10_r, roc21_r, roc45_r]
            ws.range(f"A{i}:P{i}").value = row_to_insert
            print(".", end="")
            i = i + 1
            if i % 150 == 0:
                print("\n")

    #rngused = ws.used_range
    #rngused.api.Sort
    #rngused.api.Sort(Key1=ws.range("B2").api, Key2=ws.range("C2").api, Key3=ws.range("A2").api, Order1=2, Order2=2, Header=1, Orientation=1)
    wb.save()
    wb.close()
    print("Time Difference : ", datetime.datetime.now() - start_time)


stocks_indicators()