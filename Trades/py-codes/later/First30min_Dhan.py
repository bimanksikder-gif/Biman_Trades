import logging
import datetime
import time
from datetime import timedelta
import dhanhq
from dhanhq import DhanContext
from Stock_List import *
import pandas as pd
#import yfinance as yf
import talib as ta
#import Indication

import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

'''
1. Check NZ, AUS, Japan, HongKong, China market. If any abrupt move(if any) can be found from these markets.
2. Check US market news from Dhan-news.
3. At 9:08 am, check which sector-index is moving.
4. After 9:15 am, check stocks where open=low or open=high
5. EMA_5p > EMA_15p > EMA_45p on 5min candle, then go for 'BUY'
6. EMA_5p < EMA_15p < EMA_45p on 5min candle, then go for 'SELL'
7. Take 1% profit and exit.
'''

logging.basicConfig(level=logging.INFO, filename='./Log/First-30-min.log', filemode='a', format='%(asctime)s - %(levelname)s - %(message)s')

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMjQyMjA4LCJpYXQiOjE3NjExNTU4MDgsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.NNuT9FVT0K-nGgxHp9UsiAsPf1A3-0wlBhz05EzcEjRaihVrKcjmqU7IKbPlpGUsQYMJhXJOSGZxjk5fst9Ajg'
token_id = Dhan_access.token_id

class Initial:
    today = datetime.datetime.now()
    weeknum = today.weekday()
    daydiff = 3 if weeknum == 0 else 1
    start_day = today - timedelta(days=daydiff)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        con_obj = dhanhq.dhanhq(dhan_context)
    except Exception as e:
        print("First30min # conn_object #", e)

def data_from_dhan(symbol:str, interval:int):
    data_yf = {}
    sec_id = ""
    symbol_name = ""
    segment = ""
    inst = ""
    start_date = Initial.end_str
    if interval == 5:
        start_date = Initial.start_str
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
        data_dhan = Initial.con_obj.intraday_minute_data(sec_id, segment, inst, start_date, Initial.end_str, interval)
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

def indicators(data:dict):
    ema_ind = "-"
    roc_ind = "-"
    rsi_ind = "-"
    indi_dict = {}
    closes = pd.Series(data['close']).to_numpy()
    ema5 = ta.EMA(closes, timeperiod=5)
    ema15 = ta.EMA(closes, timeperiod=15)
    ema30 = ta.EMA(closes, timeperiod=30)
    ema45 = ta.EMA(closes, timeperiod=45)
    ema_5, ema_15, ema_30, ema_45 = round(ema5[-1],2), round(ema15[-1],2), round(ema30[-1],2), round(ema45[-1],2)
    roc10 = ta.ROC(closes, timeperiod=10)
    roc21 = ta.ROC(closes, timeperiod=21)
    roc45 = ta.ROC(closes, timeperiod=45)
    roc_10, roc_21, roc_45 = round(roc10[-1],2), round(roc21[-1],2), round(roc45[-1],2)
    bb_h, bb_m, bb_l = ta.BBANDS(closes, timeperiod=21)
    bbh, bbl = round(bb_h[-1],2), round(bb_l[-1],2)
    rsi = ta.RSI(closes, timeperiod=21)
    rsi_ma = ta.EMA(rsi, timeperiod=21)
    rsi_r = round(rsi[-1], 2)

    if ema_5>ema_15 and ema_5>ema_45 :
        ema_ind = "up"
    if ema_5<ema_15 and ema_5<ema_45 :
        ema_ind = "down"
    if roc_10 > 0 and roc_21>0 and roc_45>0:
        roc_ind = 'up'
    if roc_10<0 and roc_21<0 and roc_45<0:
        roc_ind = 'down'
    if rsi_ma[-1] < rsi_r :
        rsi_ind = 'up MA'
    if rsi_ma[-1] > rsi_r :
        rsi_ind = 'down MA'

    indi_dict = {'ema':[ema_5, ema_15, ema_30, ema_45],
                 'ema_indi':[ema_ind],
                 'roc':[roc_10, roc_21, roc_45],
                 'roc_indi':[roc_ind],
                 'bb' : [bbh, bbl],
                 'rsi':[f'{rsi_r}; {rsi_ind}']
                 }
    #return [ema_5, ema_15, ema_30, ema_45, ema_ind, roc_10, roc_21, roc_45, roc_ind, bbh, bbl, rsi_r, rsi_ind]
    return indi_dict

#End of indicators(data:dict)

def first_30min():
    time920 = Initial.today.replace(hour=9, minute=20)
    if Initial.today < time920 :
        timediff = int((time920 - Initial.today).seconds / 60)
        maxidx = 5-timediff
    else:
        timediff = 3
        maxidx = 4

    #if timediff < 2:
      #  print("First30min # : Wait till 9:19 am")
       # exit()

    #stock_list = [item.split(".")[0] for item in yf_NIFTY_250]
    all_stocks = yf_NIFTY_NEXT_100 + today_pre_open
    uniqstocks = list(set(all_stocks))
    stock_list = [item.split(".")[0] for item in uniqstocks]
    indic = {}
    full_stock_dict = {}

    for stock in stock_list:
        base_dict = {}
        #data = data_from_dhan(stock, 5)
        secid = NIFTY_500_Dhan[stock]
        data1 = data_from_dhan(stock, 1)
        if len(data1) == 0:
            print(f'Data not found for {stock}')
            continue

        open_915 = data1['open'][0]
        high_915 = max(data1['high'][0:maxidx])
        low_915 = min(data1['low'][0:maxidx])
        close_915 = data1['close'][-1]

        if open_915 != low_915 and open_915 != high_915 :
            continue

        if open_915 == low_915 :
            buy_sell = 'BUY; Open=Low'
        if open_915 == high_915 :
            buy_sell = 'SELL, Open=High'

        data5 = data_from_dhan(stock, 5)
        indic = indicators(data5)    # [ema_5, ema_15, ema_30, ema_45, ema_ind, roc_10, roc_21, roc_45, roc_ind, bbh, bbl, rsi_r, rsi_ind]
        #{'ema':[ema_5, ema_15, ema_30, ema_45], 'ema_indi':[ema_ind], roc':[roc_10, roc_21, roc_45], 'roc_indi':[roc_ind], 'bb' : [bbh, bbl], 'rsi':[f'{rsi_r}; {rsi_ind}'] }

        bb_str = "<>"
        if indic['bb'][0] < close_915:
            bb_str=f'Price above BB'
        if indic['bb'][1] > close_915:
            bb_str=f'Price below BB'

        if buy_sell=='BUY; Open=Low' and indic['ema_indi'][0]=='up' and indic['roc_indi'][0]=='up':
            #print(f'\n{stock} -> {buy_sell} - BB:{bb_str} - EMA:{indic['ema_indi'][0]} - ROC:{indic['roc_indi'][0]} - RSI:{indic['rsi']}')
            full_stock_dict.update({stock : {'buy_sell':buy_sell, 'bb':bb_str, 'ema':indic['ema_indi'][0], 'roc':indic['roc_indi'][0], 'rsi':indic['rsi'][0]}})
        if buy_sell=='SELL, Open=High' and indic['ema_indi'][0]=='down' and indic['roc_indi'][0]=='down':
            #print(f'\n{stock} -> {buy_sell} - BB:{bb_str} - EMA:{indic['ema_indi'][0]} - ROC:{indic['roc_indi'][0]} - RSI:{indic['rsi']}')
            full_stock_dict.update({stock : {'buy_sell':buy_sell, 'bb':bb_str, 'ema':indic['ema_indi'][0], 'roc':indic['roc_indi'][0], 'rsi':indic['rsi'][0]}})

    #print(f'{stock} -: {buy_sell} -: {bb_str} -: {full_stock_dict["ema"]}')
    print(f'{full_stock_dict.keys()}')

# End of first_30min()
first_30min()