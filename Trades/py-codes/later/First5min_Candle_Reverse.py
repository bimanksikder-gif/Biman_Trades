import time
import datetime
from datetime import timedelta
import dhanhq
from dhanhq import DhanContext
from Stock_List import *

import warnings

warnings.filterwarnings("ignore", category=FutureWarning)
'''
1. This is part of a below strategy
    a) Find out first 5min candle.
    b) If first 5min candle is RED and it's high is crossed in next 15 mins then it will daily gainer.
    c) If first 5min candle is GREEN and it's low is crossed in next 15 mins then it will daily loosers.
    d) Run this program after 9:30 am.
    
    1. Target is trailing stop loss.
    2. SL is little less than 50% body of first 5min candle.

This is daily task as a traders.
'''

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMjQyMjA4LCJpYXQiOjE3NjExNTU4MDgsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.NNuT9FVT0K-nGgxHp9UsiAsPf1A3-0wlBhz05EzcEjRaihVrKcjmqU7IKbPlpGUsQYMJhXJOSGZxjk5fst9Ajg'
token_id = Dhan_access.token_id

class Initial:
    today = datetime.datetime.now()
    weeknum = today.weekday()
    daydiff = 3 if weeknum < 1 else 1
    predayfor5min = (today - timedelta(days=daydiff)).strftime("%Y-%m-%d")
    start_day = today - timedelta(days=72)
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
            data_dhan = Initial.con_obj.intraday_minute_data(sec_id, segment, inst, Initial.end_str, Initial.end_str, 5)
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
    currenttime = datetime.datetime.now()
    time925 = currenttime.replace(hour=9, minute=25, second=0, microsecond=0)
    time930 = currenttime.replace(hour=9, minute=30, second=0, microsecond=0)
    time935 = currenttime.replace(hour=9, minute=35, second=0, microsecond=0)
    if currenttime < time925:
        print("Wait till 9:30 am at least.")
        exit()

    idx = 1 if currenttime > time925 and currenttime < time930 else 0
    idx = 2 if currenttime > time930 else idx    #  and currenttime < time935
    #idx = 3 if currenttime > time935 and currenttime < time940 else idx    # covered by D:\Trade\Algo-Trade\CodeBase\First20min.py
    #idx = 4 if currenttime > time940 else idx

    if idx == 0:
        print("Run it later. Wait till 9:25 ...")
        exit()

    print("Current Time : ", currenttime)

    all_stocks = today_pre_open + active_stocks
    all_stocks = [item.split(".")[0] for item in all_stocks]  # yf_NIFTY_250]

    potential_stock = []

    for stock in all_stocks:
        data_5min = data_from_dhan(stock, '5m')
        if len(data_5min) == 0:
            print(f'Data not found for {stock}')
            continue

        open, high, low, close = data_5min['open'][0], data_5min['high'][0], data_5min['low'][0], data_5min['close'][0]
        body_perc = round(abs(close - open) / open * 100, 2)
        if body_perc < 0.0005 :
            print(f'Non-Decisive body: {stock}')
            print(".", end="")
            continue
        volume = data_5min['volume'][0]
        body = close - open

        red_green = "RED" if close<open else "GREEN"
        #print(f"{stock} : Big {red_green} Candle : {body_perc}%")
        close_920 = data_5min['close'][1]
        close_925 = data_5min['close'][2] if currenttime > time925 else close_920

        buy_sell = "BUY" if red_green == "RED" and max(close_920, close_925) > high else ""
        buy_sell = "SELL" if red_green == "GREEN" and min(close_920, close_925) < low else buy_sell
        if buy_sell == "":
            #print(f"No reversals for {stock}")
            continue
        sl = max(high-(high-low)*0.52, data_5min['low'][1]) if buy_sell == "BUY" else 0
        sl = min(low+(high-low)*0.52, data_5min['high'][1]) if buy_sell == "SELL" else sl
        sl = round(sl, 2)

        print(f'\n ---- {stock} : {buy_sell}; SL:{sl}  ------')
        potential_stock.append(stock)

    print(*potential_stock, sep=',')
    print("Time Difference : ", datetime.datetime.now() - currenttime)


ashol_func()