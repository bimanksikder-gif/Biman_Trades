import logging
import datetime
import time
#import time
from datetime import timedelta
import dhanhq
from dhanhq import DhanContext
from Stock_List import *
import pandas as pd
import yfinance as yf
import talib as ta
import Indication
import os
import webbrowser

import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

logging.basicConfig(level=logging.INFO, filename='./Log/Stock_Sector-Pattern.log', filemode='a', format='%(asctime)s - %(levelname)s - %(message)s')
# if you select DEBUG, it's going to log debug, info, warning, error and critical messages
# if you select INFO, it's going to log info, warning, error and critical messages'
# 'asctime' - Time when the logged message was created
# 'levelname' - Log level for the message'

logging.info("Starting Pattern.py at")
# Get list of indicators based on Daily and Weekly chart
# Get Daily chart, get intraday 15 min chart and append open-high-low-close-timestamp-volume to Daily chart
# Get Weekly chart by resample

#Log debug messages to log file

#stock_list = today_pre_open + active_stocks + biman_kite + biman_dhan + monisha_dhan + monisha_kite # + yf_NIFTY_250
stock_list = yf_NIFTY_250
#stock_list = ['ESCORTS.NS', 'HSCL.NS', 'INDUSINDBK.NS', 'BAJAJHFL.NS', 'BHARTIHEXA.NS', 'HINDUNILVR.NS', 'ICICIBANK.NS','JUBLFOOD.NS','KPITTECH.NS']

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMjQyMjA4LCJpYXQiOjE3NjExNTU4MDgsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.NNuT9FVT0K-nGgxHp9UsiAsPf1A3-0wlBhz05EzcEjRaihVrKcjmqU7IKbPlpGUsQYMJhXJOSGZxjk5fst9Ajg'
token_id = Dhan_access.token_id

class Initial:
    today = datetime.datetime.now()
    start_day = today - timedelta(days=255)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        con_obj = dhanhq.dhanhq(dhan_context)
    except Exception as e:
        print("Morning Trade # conn_object #", e)


# Engulfing Pattern, latest high>pre-High, latest-low<pre-low, latest-close>pre-open, latest-open<pre-close
# Previous candle is a red candle and later candle is a green candle
def Engulfing_Pattern(data:dict, ema_21:list, bb_l:list):      # Bullish Engulfing Pattern
    englf_str = "-"

    for i in range (1, 8) :
        pre_open = data['Open'][-i - 1]
        prev_high = data['High'][-i-1]
        prev_low = data['Low'][-i - 1]
        pre_close = data['Close'][-i-1]
        curr_open = data['Open'][-i]
        curr_high = data['High'][-i]
        curr_low = data['Low'][-i]
        curr_close = data['Close'][-i]

        if curr_close < curr_open :      # check whether previous candle was a red candle
            continue
        if pre_close > pre_open :
            continue
        if (curr_high > prev_high) and (curr_low < prev_low) and (curr_close > pre_open)  :
            englf_str = f'<font color="green">{i}th Candle Engulfing</font>'
            if prev_low < bb_l[-i-1] or curr_low < bb_l[-i] :
                englf_str = f'<font color="green"><b>{i}th Candle Engulfing - BB_L touched</b></font>'
            if curr_close > ema_21[-i] and curr_low < ema_21[-i]:
                englf_str = f'<font color="green"><b>{i}th Candle Engulfing - EMA_21 Crossed</b></font>'
            break

    return englf_str

def BB_Low_Touch(bb_l:list, lowseries:list):
    #bb_h, bb_m, bb_l = ta.BBANDS(data, timeperiod=21)
    for i in range (0, 12) :
        if (lowseries[-1-i] <= bb_l[-1-i]) :
            break
    #return (bb_candle_low, bb_candle_high)
    return i+1

def fifty_two_week_high_low(ticker_info:dict):
    fifty_two_wk_str = "-"
    stock_ltp = ticker_info.get('regularMarketPrice', 0)
    stock_52_h, stock_52_l = ticker_info.get('fiftyTwoWeekHigh', 0), ticker_info.get('fiftyTwoWeekLow', 0)
    stock_d_h, stock_d_l = ticker_info.get('dayHigh', 0), ticker_info.get('dayLow', 0)

    if stock_52_h == 0 or stock_52_l == 0:
        fifty_two_wk_str = f"No Data"
        return fifty_two_wk_str
    if abs(stock_52_h - stock_d_h) / stock_52_h < 0.03:
        if stock_d_h > stock_52_h:
            fifty_two_wk_str = f"{stock_ltp} near and above 52W_High {stock_52_h}"
        else:
            fifty_two_wk_str = f"{stock_ltp} near and below 52W_High {stock_52_h}"
    if abs(stock_52_l - stock_d_l) / stock_52_l < 0.03:
        if stock_d_l < stock_52_l:
            fifty_two_wk_str = f"{stock_ltp} near and below 52W_Low {stock_52_h}"
        else:
            fifty_two_wk_str = f"{stock_ltp} near and above 52W_Low {stock_52_h}"

    return fifty_two_wk_str
# End of fifty_two_week_high_low(stock_info:dict)

def get_roc(closes:list):
    roc_str = "-"
    roc10 = ta.ROC(closes, timeperiod=10)
    roc10_l = round(roc10[-1],2)
    roc21 = ta.ROC(closes, timeperiod=21)
    roc21_l = round(roc21[-1],2)
    roc45 = ta.ROC(closes, timeperiod=45)
    roc45_l = round(roc45[-1],2)

    if roc10[-1] > 0 and (roc10[-2]<0 or roc10[-3]<0 or roc10[-4]<0 or roc10[-5]<0):
        roc10_str = f'<font color="green">ROC_10:{roc10_l}</font>'
    elif (roc10[-1] < 0):
        roc10_str = f'<font color="red">ROC_10:{roc10_l}</font>'
    else:
        roc10_str = f'ROC_10:{roc10_l}'

    if roc21[-1] > 0 and (roc21[-2]<0 or roc21[-3]<0 or roc21[-4]<0 or roc21[-5]<0):
        roc21_str = f'<font color="green">ROC_21:{roc21_l}</font>'
    elif (roc21[-1] < 0):
        roc21_str = f'<font color="red">ROC_21:{roc21_l}</font>'
    else:
        roc21_str = f'ROC_21:{roc21_l}'

    if roc45[-1] > 0 and (roc45[-2]<0 or roc45[-3]<0 or roc45[-4]<0 or roc45[-5]<0):
        roc45_str = f'<font color="green"><b>ROC_45:{roc45_l}</b></font>'
    elif (roc45[-1] < 0):
        roc45_str = f'<font color="red"><b>ROC_45:{roc45_l}</b></font>'
    else:
        roc45_str = f'<b>ROC_45:{roc45_l}</b>'

    roc_str = f'{roc10_str}; {roc21_str}; {roc45_str}'
    return roc_str
#End of get_roc(closes:list)

def data_from_dhan(symbol:str):
    #"13", "IDX_I", "INDEX"
    #"13", "NSE_EQ", "EQUITY"
    data_yf = {}
    #data_yf = yf.download(symbol, period="10d", interval="1d", rounding=True, ignore_tz=True)
    #if len(data_yf['Open'][symbol]) > 147:
        #return data_yf
    sec_id = ""
    symbol_name = ""
    segment = ""
    inst=""
    if symbol in all_indexs_yf_dhan.keys() :
        segment = "IDX_I"
        inst = "INDEX"
        sec_id = all_indexs_yf_dhan[symbol][-1]
    else:
        segment = "NSE_EQ"
        inst = "EQUITY"
        smbl = symbol.split(".")[0]
        if smbl in NIFTY_500_Dhan.keys():    # '360ONE':'13061',
            sec_id = NIFTY_500_Dhan[smbl]
        else:
            return data_yf

    while True:
        data_dhan = Initial.con_obj.historical_daily_data(sec_id, segment, inst, Initial.start_str, Initial.end_str)
        #print(symbol,"->", data_dhan)
        #exit()
        if data_dhan.get('status') == 'success':
            data_yf.update({'Open':{symbol:data_dhan['data']['open']}})
            data_yf.update({'High':{symbol:data_dhan['data']['high']}})
            data_yf.update({'Low':{symbol:data_dhan['data']['low']}})
            data_yf.update({'Close':{symbol:data_dhan['data']['close']}})
            data_yf.update({'Volume':{symbol:data_dhan['data']['volume']}})
            break
        elif (data_dhan['remarks']['error_type'] == 'Invalid_Authentication'):
            print(f'Pattern_Dhan # Dhan API link has expired - get new Token_id')
            exit()
        elif(data_dhan['remarks']['error_type'] == 'Input_Exception'):
            break
        else:
            print(f'Pattern_Dhan # Retrying getting data for {symbol}, {sec_id} -> {data_dhan['remarks']['error_type']}...')
            time.sleep(0.8)
    #print(f'Line 141 : {data_yf}')
    return data_yf
# End of data_from_dhan(symbol)

def find_Patern(key_list:list):
    currenttime = datetime.datetime.now()
    #print("Currenttime: ", currenttime)
    daynum = currenttime.weekday()

    pattern_dict = {}

    #data_1d = yf.download(key_list, start=Initial.start_str, end=Initial.end_str, interval='1d', rounding=True, ignore_tz=True)
    data_1d = yf.download(key_list, period="3d", interval="1d", rounding=True, ignore_tz=True)
    data_1d.dropna(inplace=True)
    data_tkr = yf.Tickers(key_list)
    kota_holo = 1

    for key in key_list:
        data_info = data_tkr.tickers[key].info
        data_dhan = {'Open': {key: [0.0]}, 'High': {key: [0.0]}, 'Low': {key: [0.0]}, 'Close': {key: [0.0]},'Volume': {key: [0.0]}}
        data_dhan = data_from_dhan(key)
        #print(data_dhan)
        #exit()
        ltp = data_info.get('regularMarketPrice', 0)
        low = data_info.get('dayLow', 0)

        #data_2 = {'Open':{key:[0.0]}, 'High':{key:[0.0]}, 'Low':{key:[0.0]}, 'Close':{key:[0.0]}, 'Volume':{key:[0.0]}}
        #data = {}

        #if len(data_dhan['Close'][key]) >= 168:
        if data_dhan != {} :
            data = data_dhan
        else:
            pattern_dict.update({key: {'ltp': "-", 'bb': "-", 'engulf': "-", 'ema_crs': "-", 'rsi': "-", '52wk': "-",
                                       'dividend': "-", 'roc': "-"}})
            print(f'Line 223:{key} - etar data paoa jaini')
            kota_holo = kota_holo + 1
            continue

        #print(key, "->", data_1d['Close'][key].values.tolist(), "\n", len(data_1d['Close'][key]))
        '''
        if len(data_1d['Open'][key]) >= 168:
            data = data_1d
        else:
            #print(f'Line 211 : calling Dhan data for {key}')
            print(f'#:{kota_holo}')
            #data_dhan = data_from_dhan(key)
        '''

        def latest_series(data:list, ticker_ltp:float, series_type:str, stock:str):
            if ticker_ltp != 0 and ticker_ltp != data[-1]:
                closes = data + [ltp]
            else:
                closes = data
            return closes

        weekly_closes=[]
        i = 1
        #print(len(data['Close'][key]))
        #exit()
        while i<len(data['Close'][key]) :   #168 :
            weekly_closes = [float(data['Close'][key][-i])] + weekly_closes
            i=i+(1+daynum) if i==1 else i+7   # Mon=0, Tue=1, Wed=2
            #print(f'Line 250 : {daynum}, {len(data['Close'][key])}, and i={i}')
            #time.sleep(.5)
            #print(i, len(weekly_closes))


        data_lows = []
        data_closes_yf = data['Close'][key]#.values.tolist()  # if len(data_1d['Close'][key]) > 21 else data_dhan['Close'][key]
        data_closes = latest_series(data_closes_yf, ltp, 'Close', key)
        data_lows_yf = data['Low'][key]#.values.tolist()   # if len(data_1d['Low'][key].values.tolist()) > 21 else data_dhan['Low'][key]
        data_lows = latest_series(data_lows_yf, low, 'Low', key)

        data_closes_np = pd.Series(data_closes).to_numpy()
        w_closes_np = pd.Series(weekly_closes).to_numpy()
        candles = {'Open':data_dhan['Open'][key], 'High':data_dhan['High'][key], 'Low':data_dhan['Low'][key], 'Close':data_dhan['Close'][key]}
        #print("Pattern_Dhan # line 192", key, "->", len(candles['Open']))
        ema_5p, ema_10p, ema_20p, ema_50, ema_200, ltp_crs, ema_crs = Indication.ema_crossed(data_closes_np)
        bb_h, bb_m, bb_l = ta.BBANDS(data_closes_np, timeperiod=21)
        ema21 = ta.EMA(data_closes_np, timeperiod=21)
        engulf_str = Engulfing_Pattern(candles, ema21.tolist(), bb_l.tolist()) if len(candles['Open'])>21 else "-"
        roc_str = get_roc(data_closes_np)

        bb_touch = BB_Low_Touch(bb_l.tolist(), data_lows)
        bb_str = f'{bb_touch}th touched BB_L' if bb_touch < 10 else "-"

        RSI, RSI_chng, RSI_ma_cross = Indication.RSI_indicator((data_closes_np))
        RSI = round(RSI, 2)
        if 'up' in RSI_ma_cross :
            RSI_ma_cross = f'<font style="background-color: green;" color="white">{RSI_ma_cross}</font>'
        RSI_str = f'{RSI}; {RSI_ma_cross}'
        if len(w_closes_np)>20 :
            RSI_w, RSI_chng_w, RSI_ma_w = Indication.RSI_indicator((w_closes_np))
            RSI_w = round(RSI_w, 2)
            if 'up' in RSI_ma_w:
                RSI_ma_cross = f'<font style="background-color: green;" color="white">{RSI_ma_w}</font>'
            else:
                RSI_ma_cross = "-"
            RSI_w_str = f'{RSI_w}; {RSI_ma_cross}'
        else:
            RSI_w, RSI_chng_w, RSI_ma_w = "-", "-", "-"
            RSI_w_str = f'{RSI_w}; {RSI_ma_w}'
        RSI_str = f'<b>D</b>:{RSI_str}; <b>W</b>:{RSI_w_str}'

        fifty2_WK_str = fifty_two_week_high_low(data_info)

        ex_div_date = data_info.get('exDividendDate', 0)
        ex_div_str = datetime.datetime.fromtimestamp(ex_div_date).strftime('%d-%B-%Y') if ex_div_date != 0 else '-'
        if datetime.datetime.fromtimestamp(ex_div_date) > Initial.today:
            ex_div_str = f'<font style="background-color: green;" color="white">{ex_div_str}</font>'

        if (bb_str+engulf_str+ema_crs+fifty2_WK_str=="----" ) :
            kota_holo = kota_holo + 1
            print("!", end="")
            continue
        else:
            pattern_dict.update({key:{'ltp':ltp, 'bb':bb_str, 'engulf':engulf_str, 'ema_crs':ema_crs, 'rsi':RSI_str, '52wk':fifty2_WK_str, 'dividend':ex_div_str, 'roc':roc_str}})
            print(".", end="")
        kota_holo = kota_holo + 1  # End of for loop
        print(f".{kota_holo}", end="")

    del ema_5p, ema_10p, ema_20p, ema_50, ema_200, ltp_crs
    del data_1d, data_tkr, data_info, data
    del data_closes_np
    del candles

    execution_time = datetime.datetime.now() - currenttime
    #print("Time Difference :", execution_time)
    logging.info(f"Pattern analysis completed. Execution time: {execution_time}")
    logging.info("Program ended")

    return pattern_dict

#find_Patern()

def stock_sector():
    stock_dict= {}
    idx_dict = {}

    stock_dict = find_Patern(stock_list)
    print(f'{len(stock_dict.keys())} stocks found')
    all_idx_list = [NIFTY_500_SECTORS[item] for item in stock_dict.keys()]
    idx_list = list(set(all_idx_list))
    print(f'{len(idx_list)} index to consider')
    idx_dict = find_Patern(idx_list)
    for item in idx_list :
        if item in idx_dict:
            print(f"Line 332: Index to consider: {item}")
            continue
        else:
            idx_dict.update({item:{'ltp':"-", 'bb':"-", 'engulf':"-", 'ema_crs':"-", 'rsi':"-", '52wk':"-", 'dividend':"-", 'roc':"-"}})
    print(f'{len(idx_dict.keys())} : after ')
    return stock_dict, idx_dict

#End of stock_sector()


def create_HTML():
    currenttime = datetime.datetime.now()
    print("\nCurrentime: ", currenttime)

    # the html code which will go in the file GFG.html
    # <meta http-equiv="refresh" content="15">
    head = "<html> <head> <title>All-Stock-Index_Pattern</title>"
    html_initial = head + '''<style>
            table, th, td {
            border: 1px solid black;
            border-collapse: collapse;
            }
            body {
                background-image: url('D:/Photos/Bibhu/D5200/DSC_0310 (3).jpg');
                background-repeat: no-repeat;
                background-attachment: fixed;
                background-size: 100% 100%;
            }
            </style>
        </head> 
        <body> 
        <h2>Stock and Sector Pattern</h2> 
        <p>
        <p style='background-color:white';> This analyse last 10 candles and finds if any candle touched BB_Low.
        <p style='background-color:white';> This also finds if <b>'close'</b> price of any candle after that croses <b>high</b> or <b>low</b> of that BB_Touched candle
        <p style='background-color:white';> It also finds if any Engulfing pattern is found within that 10 candles.</p>
        <p style='background-color:white';><font color='red' size='4'>First Columns are for Stocks and 2nd part of columns are for Sectors</font></p>
        <p>Latest Run on = <b>''' + str(currenttime) + '''</b>
        <p><p>
    '''
    full_path = "<p style='background-color:white';><font color='red' size='5'><b>py " + os.path.abspath(__file__) + "</b></font></p>"
    html_initial = html_initial + full_path
    table_titles = '''
                        <table bgcolor="white" border="1" width="100%" align="center" cellspacing="0" cellpadding="5">  
                        <tr><th>Stock Name</th><th>Stock LTP</th> <th>EMA Cross</th><th>BB_L Touched</th><th>Engulf Pattern</th> 
                        <th>RSI_1D</th><th>52 Week High/Low</th><th>Ex Div Date</th><th>Stock-ROC</th>
                        <th>Index Name</th><th>Index LTP</th> <th>EMA Cross</th><th>BB_L Touched</th><th>Engulf Pattern</th> 
                        <th>RSI_1D</th><th>52 Week High/Low</th><th>Index-ROC</th></tr> '''
    table_row = ""
    table_row_prio1 = ""
    table_row_prio2 = ""
    table_row_prio3 = ""
    table_row_prio4 = ""
    table_row_prio5 = ""
    s_prio = 0.0
    i_prio = 0.0
    # str(j), str(RSI), RSI_ma_cross, str(bb_candle_low), str(bb_candle_high)
    #list_of_list = {'PRE-OPEN': today_pre_open, 'ACTIVE-STOCKS': active_stocks, 'BIMAN-KITE': biman_kite, 'BIMAN-DHAN': biman_dhan}
    all_stocks = yf_NIFTY_250
    stock_dict, idx_dict = stock_sector()
    #{key:{'ltp':ltp, 'bb':bb_str, 'engulf':engulf_str, 'ema_crs':ema_crs, 'rsi':RSI_str, '52wk':fifty2_WK_str, 'dividend':ex_div_str, 'roc':roc_str}}
    #print(f'Line 338: Indices : {len(stock_dict.keys())}')
    #print(f'Line 339: Indices : {len(idx_dict.keys())}')
    #exit()
    print(f'Line 339: Prepare HTML table rows')

    for stock in stock_dict.keys():
        index_name = NIFTY_500_SECTORS[stock]
        stock_str = f'<td> {stock} </td>'
        # print(f'{stock} -> {stock_dict.keys()}')
        stock_LTP_str = f'<td>{stock_dict[stock]['ltp']}</td>'
        stock_ema_str = f'<td>{stock_dict[stock]['ema_crs']}</td>'
        if 'up' in stock_dict[stock]['ema_crs']:
            stock_ema_str = f'<td><font style="background-color: green;" color="white">{stock_dict[stock]['ema_crs']}</font></td>'
            s_prio = 1.0
        stock_bb_str = f'<td>{stock_dict[stock]['bb']}</td>'
        if "1th" in stock_dict[stock]['bb'] or "2th" in stock_dict[stock]['bb']:
            stock_bb_str = f'<td> <font style="background-color: green;" color="white">{stock_dict[stock]['bb']}</font></td>'
            s_prio = s_prio + 0.25
        stock_englf_str = f'<td>{stock_dict[stock]['engulf']}</td>'
        stock_rsi_str = f'<td>{stock_dict[stock]['rsi']}</td>'
        stock_52wk_str = f'<td>{stock_dict[stock]['52wk']}</td>'
        if stock_dict[stock]['52wk'] != "-":
            stock_52wk_str = f'<td><font color="green">{stock_dict[stock]['52wk']}</font></td>'
            s_prio = s_prio + 0.5
        stock_div_date_str = f'<td>{stock_dict[stock]['dividend']}</td>'
        # if datetime.datetime.strptime(stock_dict[stock]['dividend'], '%d-%B-%Y') > Initial.today :
        #  f'<td bgcolor="green"><font color="white">{stock_dict[stock]['dividend']}</font></td>'
        stock_roc_str = f'<td>{stock_dict[stock]['roc']}</td>'

        index_str = f'<td>{index_name}</td>'
        idx_LTP_str = f'<td>{idx_dict[index_name]['ltp']}</td>'
        idx_ema_str = f'<td>{idx_dict[index_name]['ema_crs']}</td>'
        if 'up' in idx_dict[index_name]['ema_crs']:
            idx_ema_str = f'<td><font style="background-color: green;" color="white">{idx_dict[index_name]['ema_crs']}</font></td>'
            i_prio = 1.0
        idx_bb_str = f'<td>{idx_dict[index_name]['bb']}</td>'
        idx_englf_str = f'<td>{idx_dict[index_name]['engulf']}</td>'
        idx_rsi_str = f'<td>{idx_dict[index_name]['rsi']}</td>'
        idx_52wk_str = f'<td>{idx_dict[index_name]['52wk']}</td>'
        if idx_dict[index_name]['52wk'] != "-":
            idx_52wk_str = f'<td><font color="green">{idx_dict[index_name]['52wk']}</font></td>'
            i_prio = i_prio + 0.4
        idx_roc_str = f'<td>{idx_dict[index_name]['roc']}</td>'

        def prepare_row():
            row = (
                    "<tr>" + stock_str + stock_LTP_str + stock_ema_str + stock_bb_str + stock_englf_str + stock_rsi_str + stock_52wk_str +
                    stock_div_date_str + stock_roc_str + index_str + idx_LTP_str + idx_ema_str + idx_bb_str + idx_englf_str + idx_rsi_str + idx_52wk_str +
                    idx_roc_str +  "</tr>\n")
            return row

        if 'up' in stock_dict[stock]['ema_crs'] :
            table_row_prio1 = table_row_prio1 + prepare_row()
            s_prio = 0
            i_prio = 0
        elif 'up' in idx_dict[index_name]['ema_crs'] :
            table_row_prio2 = table_row_prio2 + prepare_row()
            s_prio = 0
            i_prio = 0
        elif (stock_dict[stock]['52wk'] != "-") :
            table_row_prio3 = table_row_prio3 + prepare_row()
            s_prio = 0
            i_prio = 0
        elif ( "1th" in stock_dict[stock]['bb'] or "2th" in stock_dict[stock]['bb']) :
            table_row_prio4 = table_row_prio4 + prepare_row()
            s_prio = 0
            i_prio = 0
        elif idx_dict[index_name]['52wk'] != "-" :
            table_row_prio5 = table_row_prio5 + prepare_row()
            s_prio = 0
            i_prio = 0
        else :
            table_row = table_row + prepare_row()
        #table_str = table_str + table_row

    html_ending = "</table><p> </body>  </html>"
    final_html = html_initial + table_titles + table_row_prio1 + table_row_prio2 + table_row_prio3 + table_row_prio4 + table_row_prio5 + table_row + html_ending
    filename = f'D:/Trade/Algo-Trade/Stock-Sector_Pattern_AllStocks.html'

    del table_row, table_row_prio1, table_row_prio2, table_row_prio3, table_row_prio4, table_row_prio5
    del stock_dict, idx_dict
    # writing the code into the file
    f = open(filename, 'w')
    f.write(final_html)
    # close the file
    f.close()
    del final_html
    print("Time Difference : ", datetime.datetime.now() - currenttime)

    chrome_path = "C:/Program Files/Google/Chrome/Application/chrome.exe %s"
    webbrowser.get(chrome_path).open(filename)

create_HTML()
