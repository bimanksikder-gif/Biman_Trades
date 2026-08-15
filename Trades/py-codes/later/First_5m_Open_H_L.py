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
1. This is part of a below strategy
    a) Find out which stock has opened 5% above or below BB_H or BB_L
    b) There is a possibility that those stocks will revive till 1% within first 30-45 minutes.
So, prepare the BB and other parameters in an excel on previous day; before 8:45 am.  -> this program is preparing this excel file.
While opening the market at 9:15, check which stocks have opened above or below. -> Need to create that program which will read excel that is prepared via this program.

This is daily task as a trader`.
'''

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMjQyMjA4LCJpYXQiOjE3NjExNTU4MDgsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.NNuT9FVT0K-nGgxHp9UsiAsPf1A3-0wlBhz05EzcEjRaihVrKcjmqU7IKbPlpGUsQYMJhXJOSGZxjk5fst9Ajg'
token_id = Dhan_access.token_id

class Initial:
    today = datetime.datetime.now()
    weeknum = today.weekday()
    daydiff = 3 if weeknum < 1 else 1
    predayfor5min = (today - timedelta(days=daydiff)).strftime("%Y-%m-%d")
    start_day = today - timedelta(days=1)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        con_obj = dhanhq.dhanhq(dhan_context)
    except Exception as e:
        print("Morning Trade # conn_object #", e)
# End of Initial Class


#stock_list = ['SBIN', 'HDFCBANK']
#stock_list = yf_NIFTY_250
stock_list = yf_NIFTY100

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

        data_dhan = Initial.con_obj.intraday_minute_data(sec_id, segment, inst, Initial.end_str, Initial.end_str, 1)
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
    time916 = Initial.today.replace(hour=9, minute=16, second=0, microsecond=0)
    time920 = Initial.today.replace(hour=9, minute=20, second=0, microsecond=0)
    candle_no = ((Initial.today - time916).total_seconds()/60) if Initial.today < time920 else 4

    for stk in stock_list:
        stock = stk.split(".")[0]
        data1min = data_from_dhan(stock)
        if not data1min:
            continue

        if data1min['open'][0] == max(data1min['high'][0:candle_no]) :
            open_h_l = "Open=High"
            buysell = "SELL"
        elif data1min['open'][0] == min(data1min['low'][0:candle_no]) :
            open_h_l = "Open=Low"
            buysell = "BUY"
        else:
            buysell = "-"
            open_h_l = "-"

        if open_h_l != "-" :
            print(stock, " -> ", buysell, " -> ",  open_h_l, " -> ", data1min['open'][0])
    pass

ashol_func()