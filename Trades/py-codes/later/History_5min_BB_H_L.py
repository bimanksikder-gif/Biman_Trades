import time
import datetime
from datetime import timedelta, date
import talib as ta
import pandas as pd
import Indication
import xlwings
import dhanhq
from dhanhq import DhanContext

import Stock_List
from Stock_List import *

import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
'''
This is to find out if a stock is opened above BB_H or below BB_L (of 5min candle) then how much did price move HIGH/LOW during next 1 hour of that day.
Critical part is to find out the index of 9:15am candle of a day.
Consider all the indicators of previous day, not on the same day. Same-day indicators are generated after the market close, not at the beginning of the market. 
Total stocks to find 500.
Dhan provides only 10k candles data.
Put that data in an excel sheet.
'''

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMjQyMjA4LCJpYXQiOjE3NjExNTU4MDgsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.NNuT9FVT0K-nGgxHp9UsiAsPf1A3-0wlBhz05EzcEjRaihVrKcjmqU7IKbPlpGUsQYMJhXJOSGZxjk5fst9Ajg'
token_id = Dhan_access.token_id

class Initial:
    today = datetime.datetime.now()
    start_day = today - timedelta(days=90)   # 5min data is avaialble only for 90 days in Dhan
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
    data_0 = {}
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
            return data_0

    while True:
        data_dhan = Initial.con_obj.intraday_minute_data(sec_id, segment, inst, Initial.start_str, Initial.end_str, 5)
        #data_dhan = Initial.con_obj.historical_daily_data(sec_id, segment, inst, Initial.start_str, Initial.end_str)
        #print(symbol,"->", data_dhan)
        if data_dhan.get('status') == 'success':
            data_df = pd.DataFrame(data_dhan['data'])
            data_df['timestamp'] = pd.to_datetime(data_df['timestamp'], unit='s', origin='unix',
                                                  utc=True).dt.tz_convert('Asia/Kolkata')
            return data_df
        elif (data_dhan['remarks']['error_type'] == 'Invalid_Authentication'):
            print(f'Pattern_Dhan # Dhan API link has expired - get new Token_id')
            exit()
        elif (data_dhan['remarks']['error_type'] == 'Input_Exception'):
            break
        else:
            #print(f'Pattern_Dhan # Retrying getting data for {symbol}, {sec_id} -> {data_dhan['remarks']['error_type']}...')
            print(".", end="")
            time.sleep(0.8)
    return data_0
# End of data_from_dhan(symbol)

#stock_list = ['TCS', 'HDFCBANK']
stock_list = Stock_List.NIFTY_500_Dhan

def eta_center_func():
    start_time = datetime.datetime.now()
    filename = f"D:/Trade/Algo-Trade/CodeBase/BB_5m_H_L_Open.xlsx"
    wb_c = xlwings.Book()
    #wb_c.save("D:/Trade/Algo-Trade/CodeBase/Stocks_Indicators_" + Initial.end_str + ".xlsx")
    wb_c.save(filename)
    wb_c.close()
    #wb = xlwings.Book("D:/Trade/Algo-Trade/CodeBase/Stocks_Indicators_" + Initial.end_str + ".xlsx")
    wb = xlwings.Book(filename)
    ws = wb.sheets['Sheet1']
    ws.range(f"A{1}:P{1}").value = ['Symbol', 'Date', 'Open', 'Buy Sell', 'Open Vs BB %', 'Open-High-Low', 'Profit % Next 1hr', 'SL % Next 1hr']

    i=2
    for stock in stock_list :
        data5_df = data_from_dhan(stock)
        if len(data5_df) == 0:
            print(f'Data not found for {stock}')
            continue
        #print(f"{data5_df['timestamp'].iloc[0]} to {data5_df['timestamp'].iloc[-1]} for {stock}")
        #print(f"Dekhi ki dichhe : {data5_df['timestamp'].iloc[0]}; {data5_df['timestamp'].iloc[150]}")
        close_np = pd.Series(data5_df['close']).to_numpy()
        bb5_h, bb5_m, bb5_l = ta.BBANDS(close_np, timeperiod=21)

        day = 75
        while day  < len(data5_df['open']):     # only 90 days of 5min data available in Dhan
            day915_open = data5_df['open'][(day)]
            day915_high = data5_df['high'][(day)]
            day915_low = data5_df['low'][(day)]
            if data5_df['timestamp'][(day)].hour != 9 or data5_df['timestamp'][(day)].minute != 15 :
                day = day + 1
                continue
            day915_date = data5_df['timestamp'][(day)].strftime("%Y-%m-%d %H:%M:%S")
            #print(stock, "->", day915_date)

            open_h_l = "Open=High" if day915_open == day915_high else "-"
            open_h_l = "Open=Low" if day915_open == day915_low else open_h_l

            open_bb_diff = (day915_open - bb5_h[day-1])/day915_open * 100 if day915_open > bb5_h[day-1] else 0.0
            open_bb_diff = (day915_open - bb5_l[day-1])/day915_open * 100 if day915_open < bb5_l[day-1] else open_bb_diff
            if open_bb_diff > 2 or open_bb_diff < -2 :
                buy_sell = "BUY" if day915_open < bb5_l[day-1] else "SELL"
                profit = max(data5_df['high'][day:day+8]) - day915_open if buy_sell == "BUY" else day915_open - min(data5_df['low'][day:day+8])
                profit_perc = (profit / day915_open) * 100
                sl = day915_low - day915_open if buy_sell == "BUY" else day915_open - day915_high
                sl_perc = (sl / day915_open) * 100
                row_to_insert = [stock, day915_date, float(day915_open), buy_sell, float(round(open_bb_diff,2)), open_h_l, float(round(profit_perc,2)), float(round(sl_perc,2))]
                ws.range(f"A{i}:P{i}").value = row_to_insert
                #print(row_to_insert)
                print(".", end="")
                i = i + 1
                if i % 150 == 0:
                    print("\n")

            day = day + 75
    wb.save()
    wb.close()
    print("Time Difference : ", datetime.datetime.now() - start_time)

eta_center_func()