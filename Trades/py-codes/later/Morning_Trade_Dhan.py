import time
import dhanhq
from dhanhq import DhanContext
import datetime
from datetime import timedelta
import pandas as pd
import talib as ta
#import nsepython as nse
#from nsepython import *
#import yfinance as yf
import Indication
#import logging
import os
import webbrowser

from Stock_List import *

import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

# Take first 5 min and 15 min high-low
# Wait till 9:20 am and 9:35 am to see if the price closes above high or below low
# Add some other indicators and take trade; if low breaks then sell, if high breaks then buy. Go with trailing SL.
# Check success-failure at the end of day

stock_list = today_pre_open + active_stocks + biman_kite + biman_dhan
#print(f'Line number 25 : length : ', len(stock_list))
#stock_list = ["TATAMOTORS.NS", "RELIANCE.NS", "TATASTEEL.NS", "HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS", "INFY.NS", "TCS.NS"]
#print(f'Line number 25 : length : ', len(stock_list))

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMjQyMjA4LCJpYXQiOjE3NjExNTU4MDgsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.NNuT9FVT0K-nGgxHp9UsiAsPf1A3-0wlBhz05EzcEjRaihVrKcjmqU7IKbPlpGUsQYMJhXJOSGZxjk5fst9Ajg'
token_id = Dhan_access.token_id

class Initial:
    today = datetime.datetime.now()
    start_day = today - timedelta(days=47)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        con_obj = dhanhq.dhanhq(dhan_context)
    except Exception as e:
        print("Morning Trade # conn_object #", e)


def OBV_str(closes:list, volumes:list):
    vol_nump = pd.Series(volumes).to_numpy()
    obv = ta.OBV(closes, vol_nump)
    obv_ema = ta.EMA(obv, timeperiod=13)
    #print(obv_ema.iloc[-1], obv.iloc[-1])

    obv_str = f'-'

    if (obv[-1] > obv_ema[-1]):
        obv_str = f'OBV above MA'
    else:
        obv_str = f'OBV below MA'

    for i in range(0, 12) :
        if (obv[-1-i] > obv_ema[-1-i]) and (obv[-2-i] < obv_ema[-2-i]):
            obv_str = f'{i}th : OBV above MA'
            break
        if (obv[-1 - i] < obv_ema[-1 - i]) and (obv[-2 - i] > obv_ema[-2 - i]):
            obv_str = f'{i}th : OBV below MA'
            break

    return obv_str

def fail_success(data:dict, buy_sell:str, mins:str):
    fail_success_str = "-"
    day_close, day_low, day_high, trade_entry = 0, 0, 0, 0
    day_close = data['close'][-3]
    if mins == '5m':
        trade_entry = data['close'][1]
        day_high = max(data['high'][2:])
        day_low = min(data['low'][2:])
    if mins == '15m':
        trade_entry = data['close'][3]
        day_high = max(data['high'][4:])
        day_low = min(data['low'][4:])

    if buy_sell == "BUY":
        SL_perc = (trade_entry - day_low) / trade_entry * 100
        SL_perc = round(SL_perc, 2)
        end_day_per = (day_close - trade_entry) / trade_entry * 100
        end_day_per = round(end_day_per, 2)
        max_change_per = (day_high - trade_entry) / trade_entry * 100
        max_change = round(max_change_per, 2)
        if (end_day_per > 0.8) or (max_change > 0.8):
            #fail_success_str = f'<td><font color="green">Success - EndDay:{end_day_per}% / DayHigh:{max_change}%; Max SL:{SL_perc}%</font></td>'
            fail_success_str = f'Success - EndDay:{end_day_per}% / DayHigh:{max_change}%; Max SL:{SL_perc}%'
        else:
            fail_success_str = f'Fail - EndDay:{end_day_per}% / DayHigh:{max_change}%; Max SL:{SL_perc}%'

    if buy_sell == "SELL":
        SL_perc = (trade_entry - day_high) / trade_entry * 100
        SL_perc = round(SL_perc, 2)
        end_day = (day_close - trade_entry) / trade_entry * 100
        end_day = round(end_day, 2)
        max_change = (day_low - trade_entry) / trade_entry * 100
        max_change = round(max_change, 2)
        if (end_day < -0.8) or (max_change < -0.8):
            fail_success_str = f'Success - EndDay:{end_day}% / DayLow:{max_change}%; Max SL:{SL_perc}%'
        else:
            fail_success_str = f'Fail - EndDay:{end_day}% / DayHigh:{max_change}%; Max SL:{SL_perc}%'

    return fail_success_str

#End of
#find_fail_success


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

def stock_indicators(potn_stock:list):
    data15 = {}
    data_1D = {}

    def resample_1d(resample_data:dict):
        data_df = pd.DataFrame(resample_data)
        #print(data_df.keys())
        #exit()
        data_df['timestamp'] = pd.to_datetime(data_df['timestamp'], unit='s', origin='unix', utc=True).dt.tz_convert('Asia/Kolkata')  # this works fine
        data_df.set_index('timestamp', inplace=True)

        data1d = data_df.resample('1D').agg({'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last', 'volume': 'sum'})
        data1d.dropna(inplace=True)

        return data1d

    for stock in (potn_stock) :
        #stock = potn_stock[i]#.split(".")[0]
        secid = NIFTY_500_Dhan[stock]
        #print("Stock Name : ",stock)
        while True:
            fetch_data = Initial.con_obj.intraday_minute_data(secid, "NSE_EQ", "EQUITY", Initial.start_str, Initial.end_str, 15)
            if fetch_data.get('status') == 'success':
                break
            else:
                #print(f"15min Data fetch failed for {stock} - {secid}, retrying...")
                print("#", end="")
                time.sleep(.8)
        data = fetch_data['data']

        #data_df = pd.DataFrame(data)
        #data_df['timestamp'] = pd.to_datetime(data_df['timestamp'], unit='s', origin='unix', utc=True).dt.tz_convert('Asia/Kolkata')   # this works fine
        #data_df.set_index('timestamp', inplace=True)

        data15.update({stock:data})
        data1d = resample_1d(data)
        data_1D.update({stock:data1d})

    df = pd.DataFrame(data15[stock])
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s', origin='unix', utc=True).dt.tz_convert('Asia/Kolkata')
    df.set_index('timestamp', inplace=True)

    today = datetime.datetime.today()
    today_915 = today.replace(hour=9, minute=15, second=00, microsecond=0)
    today_930 = today.replace(hour=9, minute=30, second=00, microsecond=0)

    idx_for_915 = df['open'].index.get_loc(str(today_915))

    dict_return = {}

    for stk in data15.keys():
        stock = stk.split(".")[0]

        def price_position():
            pre_candle = "-"
            prc_pos = "-"
            if (data_1D[stock]['close'][-2] > data_1D[stock]['open'][-2]):   # Pre-day candle is green
                pre_candle = "Pre candle <font color='green'><b>green</b></font>; "
                if data_1D[stock]['close'][-1] > data_1D[stock]['close'][-2]:
                    prc_pos = f"{pre_candle}<font color='green'>Prc above pre-body</font>"
                if data_1D[stock]['close'][-1] < data_1D[stock]['open'][-2]:
                    prc_pos = f"{pre_candle}<font color='red'>Prc below pre-body</font>"
            if (data_1D[stock]['close'][-2] < data_1D[stock]['open'][-2]) :    # Pre-day candle is red
                pre_candle = "Pre candle <font color='green'><b>red</b></font>; "
                if data_1D[stock]['close'][-1] < data_1D[stock]['close'][-2]:
                    prc_pos = f"{pre_candle}<font color='red'>Prc below pre-body</font>"
                if data_1D[stock]['close'][-1] > data_1D[stock]['open'][-2]:
                    prc_pos = f"{pre_candle}<font color='green'>Prc above pre-body</font>"
            if data_1D[stock]['close'][-1] > data_1D[stock]['high'][-2] :
                prc_pos = f"{pre_candle}<font color='green'>Prc above pre-high</font>"
            if data_1D[stock]['close'][-1] < data_1D[stock]['low'][-2] :
                prc_pos = f"{pre_candle}<font color='red'>Prc below pre-low</font>"
            return  prc_pos

        data_close_np = (pd.Series(data15[stock]['close'][0:idx_for_915])).to_numpy()
        data_1d_close_np = (pd.Series(data_1D[stock]['close'][0:-2])).to_numpy()

        bb_h, bb_m, bb_l = ta.BBANDS(data_close_np, timeperiod=21)
        RSI, RSI_chng, RSI_ma_cross = Indication.RSI_indicator((data_close_np))
        RSI_1d, RSI_1d_chng, RSI_1d_ma_cross = Indication.RSI_indicator((data_1d_close_np))
        ema_5p, ema_10p, ema_20p, ema_50, ema_200, ltp_crs, ema_crs = Indication.ema_crossed(data_close_np)
        price_pos = price_position()
        roc_15 = get_roc(data_close_np)
        roc_1d = get_roc(data_1d_close_np)

        #obv_str = OBV_str(data_close_np, data15[stock]['volume'][0:idx_for_915])
        #obv_str = f'{obv_str}'
        RSI_15m = round(RSI,2)
        RSI_1d = round(RSI_1d,2)
        RSI_15m_crs = RSI_ma_cross

        bb_h = round(bb_h[-1],2)
        bb_l = round(bb_l[-1],2)

        #RSI_15m, RSI_15m_cross, RSI_1d, RSI_1d_cross, ema_cross, LTP_cross, bb_h, bb_l, obv_str = stock_15m_indicators(data_5m)      # calling this function  at line number 270
        inter_list = [str(RSI_15m), str(RSI_15m_crs), str(RSI_1d), RSI_1d_ma_cross, ema_crs, ltp_crs, price_pos, roc_15, roc_1d]
        dict_return.update({stock: inter_list})

    return dict_return
#End of stock_15m_indicators()

def merge_5m_15m(data_5m:dict, data_15m:dict):
    union_stocks = [value for value in data_5m.keys() if value in data_15m.keys()]
    dict_return = {}
    for item in union_stocks:   # Stocks are available both in data_5m and data_15m
        dict_return.update({item: {'5minBuySell': data_5m[item]['buySell'], '5minChange%': data_5m[item]['Change%'], '5minFailSuccess': data_5m[item]['failSuccess'],
                                   '15minBuySell': data_15m[item]['buySell'], '15minChange%': data_15m[item]['Change%'], '15minFailSuccess': data_15m[item]['failSuccess']}})
        data_5m.pop(item)
        data_15m.pop(item)

    for stock in data_5m.keys():     # Stocks are available only in data_5m
        dict_return.update({stock: {'5minBuySell': data_5m[stock]['buySell'], '5minChange%': data_5m[stock]['Change%'], '5minFailSuccess': data_5m[stock]['failSuccess']}})
        dict_return[stock].update({'15minBuySell':"-", '15minChange%':"-", '15minFailSuccess':"-"})

    for key in data_15m.keys():             # Stocks are available only in data_15m
        dict_return.update({key: {'5minBuySell':"-", '5minChange%':"-", '5minFailSuccess':"-"}})
        dict_return[key].update({'15minBuySell': data_15m[key]['buySell'], '15minChange%': data_15m[key]['Change%'], '15minFailSuccess': data_15m[key]['failSuccess']})

    for key in dict_return.keys():
        if '5minBuySell' not in dict_return[key].keys():
            #print(f'Line 163 : {key}')
            dict_return[key].update({'5minBuySell':"-", '5minChange%':"-", '5minFailSuccess':"-"})
        if '15minBuySell' not in dict_return[key].keys():
            print(f'Line 166 : {key}')
            dict_return[key].update({'15minBuySell':"-", '15minChange%':"-", '15minFailSuccess':"-"})

    return dict_return
#End of merge_5m_15m()

def first_candle_cross(data_5m:dict):
    dict_5m = {}
    dict_15m = {}
    fail_success_5m = "-"
    fail_success_15m = "-"

    current_time = datetime.datetime.now()   # datetime.datetime.now()
    time915 = current_time.replace(hour=9, minute=15, second=00, microsecond=0)
    time925 = current_time.replace(hour=9, minute=25, second=00, microsecond=0)
    time935 = current_time.replace(hour=9, minute=35, second=00, microsecond=0)
    time1515 = current_time.replace(hour=15, minute=30, second=00, microsecond=0)

    data_df = pd.DataFrame(data_5m)

    #data_df['timestamp'] = pd.to_datetime(data_df['timestamp'], unit='s', origin='unix', utc=True).dt.tz_convert('Asia/Kolkata')  # this works fine
    #data_df.set_index('timestamp', inplace=True)
    idx915 = 0

    stk_lst = data_df.keys().to_list()

    for stock in stk_lst:
        open_915, high_915, low_915 = data_df[stock]['open'][idx915], data_df[stock]['high'][idx915], data_df[stock]['low'][idx915]
        close_920 = data_df[stock]['close'][idx915+1]
        tenminchange = abs((close_920 - open_915))/open_915*100

        def candle_cross(close, high, low):
            buy_sell = "-"
            base_dict = {}
            change = 0.0
            if open_915 == low_915:
                buy_sell = "Open=Low"
            if open_915 == high_915:
                buy_sell = "Open=High"
            if close > high:
                buy_sell = "BUY; " + buy_sell
                change = round((close - high) / high * 100,2)
            if close < low:
                buy_sell = "SELL; " + buy_sell
                change = round((close - low) / low * 100,2)
            base_dict.update({stock: {'buySell':buy_sell, 'Change%':str(change)}})
            return base_dict

        if (current_time > time925):
            if ((close_920 < low_915) or (close_920 > high_915)) or (open_915==low_915) or (open_915==high_915):
                got_dict_5 = candle_cross(close_920, high_915, low_915)
                dict_5m.update(got_dict_5)
                dict_5m[stock].update({'failSuccess': fail_success_5m})

        if current_time > time935:
            #idx_for_930 = data_5m['Close'].index.get_loc(time930)  # this is geenrated at 9:35
            idx930 =  2
            idx930 = idx915 + 2
            high_till_930 = max(data_5m[stock]['high'][idx915:idx930])
            low_till_930 = min(data_5m[stock]['low'][idx915:idx930])
            #close_at_935 = data_5m['Close'][stock].iloc[idx_for_930]
            close_at_935 = data_5m[stock]['close'][idx930+1]
            if (close_at_935 > high_till_930) or (close_at_935 < low_till_930):
                got_dict_15 = candle_cross(close_at_935, high_till_930, low_till_930)
                dict_15m.update(got_dict_15)
                dict_15m[stock].update({'failSuccess':fail_success_15m})

    initial_dict = merge_5m_15m(dict_5m, dict_15m)
    #print(f"Initial dict - line 239: {initial_dict}")
    return initial_dict

#End of
#first_candle_cross("pre-open")

def morning_trade():
    current_time = datetime.datetime.now()
    time925 = current_time.replace(hour=9, minute=25, second=00, microsecond=0)
    time1515 = current_time.replace(hour=15, minute=15, second=00, microsecond=0)
    if (current_time < time925):
        print(f"Wait till 9:25")
        exit()

    data5 = {}

    for i in range(len(stock_list)) :
        stock = stock_list[i].split(".")[0]
        secid = NIFTY_500_Dhan[stock]

        #print("Stock Name : ",stock)
        print(".", end="")
        while True:
            fetch_data = Initial.con_obj.intraday_minute_data(secid, "NSE_EQ", "EQUITY", Initial.end_str, Initial.end_str, 5)
            if fetch_data.get('status') == "success":
                data = fetch_data['data']
                data5.update({stock: data})
                break
            elif (fetch_data['remarks']['error_type'] == 'Invalid_Authentication'):
                print(f'Pattern_Dhan # Dhan API link has expired - get new Token_id')
                exit()
            elif (fetch_data['remarks']['error_type'] == 'Input_Exception'):
                print(f'{stock} -> {fetch_data['remarks']}')
                break
            else:
                #print(f"5min Data fetch failed for {stock} - {secid}, retrying...")
                print("#")
                time.sleep(.8)

        #data = fetch_data['data']
        #data5.update({stock:data})

    #print(data5.keys())
    #exit()
    init_dict = first_candle_cross(data5)
    # RSI_15m, RSI_15m_cross, RSI_1d, RSI_1d_cross, ema_cross, LTP_cross, bb_h, bb_l, obv_str = stock_15m_indicators(data_5m)
    # 'COCHINSHIP.NS': {'5minBuySell': '', '5minChange%': '0.0', '5minFailSuccess': '-', '15minBuySell': 'SELL', '15minChange%': '-0.03', '15minFailSuccess': '-'}
    # 15minRSI, 15minRSI_cross, 15minEMA_cross, 15minLTP_cross, 15minOBV_up_low
    dict_15 = stock_indicators(init_dict.keys())        # return at line number 137
    print(len(init_dict), "stocks found from 5m/15m candle breakout")

    if current_time > time1515:
        for stk in init_dict.keys():
            buy_sell_5m = str(init_dict[stk]['5minBuySell'])
            buy_sell_15m = str(init_dict[stk]['15minBuySell'])
            fail_success_5m = fail_success(data5[stk], buy_sell_5m, '5m')
            fail_success_15m = fail_success(data5[stk], buy_sell_15m, '15m')
            init_dict[stk]['5minFailSuccess'] = fail_success_5m
            init_dict[stk]['15minFailSuccess'] = fail_success_15m

    return init_dict, dict_15
# End of
#morning_trade()


def create_HTML():
    startTime = datetime.datetime.now()
    print("\nCurrentime: ", startTime)

    # the html code which will go in the file GFG.html
    # <meta http-equiv="refresh" content="15">
    head = "<html> <head> <title>Morning Trade</title>"
    html_initial = head + """<style>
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
        <h2>Breakout at 9:20 and 9:35</h2> 
        <p><p>
        <p>Latest Run on = <b>""" + str(startTime) + """</b>
        <p style='background-color:white';> This shows first 5min candle breakout and first 15min candle breakout</p>
        <p style='background-color:white';> This capture results if trade is taken at 9:25 and 9:35 according to above suggestion</p>
        <p style='background-color:white';><font color="blue"> End Day% = [Close at 15:15 - close at 9:35]; \t  DayHigh/Low% = [Day High/Low - price at 9:20]</font> <p><p>
        <p><p>"""

    full_path = "<p style='background-color:white';><font color='black' size='5'><b>py " + os.path.abspath(__file__) + "</b></font></p>"
    html_initial = html_initial + full_path

    def prepare_indicators(data:list):     # [str(RSI_15m), str(RSI_15m_crs), str(RSI_1d), RSI_1d_ma_cross, ema_crs, ltp_crs, price_pos, roc_15, roc_1d]
        # 15M_RSI-1D_RSI,   15M_RSI_Cross-1D_RSI_Cross, EMA_Cross,  LTP_Cross,  BB-H,   BB-L,   OBV up/low

        RSI_15_str = f'{str(data[0])}'
        RSI_1d_str = f'{str(data[2])}'
        if float(data[0]) > 50:
            RSI_15_str = "<font color='green'><b>"+str(data[0])+"</b></font>"
        if float(data[2]) > 60 :
            RSI_1d_str = "<font color='green'><b>"+str(data[2])+"</b></font>"

        #RSI_str = "<td>15M_RSI:" + RSI_15_str + "; 1D_RSI:" + RSI_1d_str + "</td>"

        RSI_15m_crs_str = f'{str(data[1])}'
        RSI_1d_crs_str = f'{str(data[3])}'
        if 'up' in data[1]:
            RSI_15m_crs_str = "<font color='green'> "+str(data[1])+"</font>"
        if 'down' in data[1]:
            RSI_15m_crs_str = "<font color='red'>"+str(data[1])+"</font>"
        if 'up' in data[3]:
            RSI_1d_crs_str = "<font color='green'>"+str(data[3])+"</font>"
        if 'down' in data[3]:
            RSI_1d_crs_str = "<font color='red'>"+str(data[3])+"</font>"
        #RSI_Crs_str = "<td>15Min: " + RSI_15m_crs_str + "; 1D: " + RSI_1d_crs_str + "</td>"
        RSI_15 = f'<td>{RSI_15_str}; {RSI_15m_crs_str}</td>'
        RSI_1d = f'<td>{RSI_1d_str}; {RSI_1d_crs_str}</td>'

        ema_cross_str = f'<td>{data[4]}</td>'
        if 'up' in data[4]:
            ema_cross_str = "<td><font color='green'>EMA_Cross: "+str(data[4])+"</font></td>"
        if 'down' in data[4]:
            ema_cross_str = "<td><font color='red'>EMA_Cross: "+str(data[4])+"</font></td>"

        ltp_crs_str = f'<td>{data[5]}</td>'
        if 'up' in data[5]:
            ltp_crs_str = "<td><font color='green'>LTP_Cross: "+str(data[5])+"</font></td>"
        if 'down' in data[5]:
            ltp_crs_str = "<td><font color='red'>LTP_Cross: "+str(data[5])+"</font></td>"

        prc_pos = f'<td>{data[6]}</td>'
        roc_15 = f'<td>{data[7]}</td>'
        roc_1d = f'<td>{data[8]}</td>'
        if 'up' in data[8]:
            obv_str = "<td><font color='green'>OBV up/low: "+str(data[8])+"</font></td>"
        if 'down' in data[8]:
            obv_str = "<td><font color='red'>OBV up/low: "+str(data[8])+"</font></td>"

        #return_str = RSI_str + RSI_Crs_str + ema_cross_str + ltp_crs_str + bb_h_str + bb_l_str + obv_str
        return_str = RSI_15 + RSI_1d + ema_cross_str + ltp_crs_str + prc_pos + roc_15 + roc_1d

        return return_str
#End of prepare_indicators()

    def prepare(col_data:str):
        fcolor = "black"
        bcolor = "white"
        if 'up' in col_data or 'BUY;' in col_data or 'Success' in col_data:
            fcolor = "green"
        if 'down' in col_data or 'SELL;' in col_data or 'Fail' in col_data:
            fcolor = "red"
        return_str = f'<td bgcolor={bcolor}><font color={fcolor}>{col_data}</font></td>'
        return return_str

    # additonal_dict = {stock:[str(RSI_15m), str(RSI_15m_crs), str(RSI_1d), RSI_1d_ma_cross, ema_crs, ltp_crs, price_pos, roc_15, roc_1d]}
    # base_dict = # 'COCHINSHIP.NS': {'5minBuySell': '', '5minChange%': '0.0', '5minFailSuccess': '-', '15minBuySell': 'SELL', '15minChange%': '-0.03', '15minFailSuccess': '-'}
    base_dict, additonal_dict = morning_trade()
    #print("Line 429 : stocks base_dict:", base_dict.keys())
    #print("Line 430 : stocks additional :", additonal_dict.keys())
    #exit()

    #list_of_list = [today_pre_open, active_stocks, biman_kite, biman_dhan]
    list_of_list = {'PRE-OPEN':today_pre_open, 'ACTIVE-ACTIVE':active_stocks}   #, 'BIMAN-KITE':biman_kite, 'BIMAN-DHAN':biman_dhan}

    multi_table = ""
    for key, value in list_of_list.items():
        # common_stks = [stk for stk in value if value in base_dict.keys()]
        table_str = "<font style='background-color:white'; color='blue'><b>"+key + ": </b></font>" +  '''
                <table bgcolor="white" border="1" width="100%" align="center" cellspacing="0" cellpadding="5">  
                <tr><th>Stock Name</th> <th>5min-Buy/Sell</th><th>5min-Change%</th><th>5min-Fail/Success</th><th>15min-Buy/Sell</th><th>15min-Change%</th><th>15min-Fail/Success</th>
                <th>15M RSI</th><th>1D RSI</th><th>15M EMA_Cross</th><th>15M LTP_Cross</th> <th>1D Price Position</th><th>ROC 15m</th><th>ROC 1D</th></tr> 
            '''
        potn_stock = base_dict.keys()
        common_stock = [item for item in potn_stock if item+".NS" in value]
        if len(common_stock) == 0:
            print("Line 504 : Length of common_stock:", len(common_stock))
            continue

        succ_5m = 0
        succ_15m = 0
        fail_5m = 0
        fail_15m = 0
        for stock in common_stock:
            stock_str = prepare(stock)
            buySell_5m_str = prepare(base_dict[stock]['5minBuySell'])
            change_5m_str = prepare(base_dict[stock]['5minChange%'])
            fail_success_5m_str = prepare(base_dict[stock]['5minFailSuccess'])
            if 'Success' in base_dict[stock]['5minFailSuccess']:
                succ_5m = succ_5m + 1
                fail_success_5m_str = f'<td><font color="green">{base_dict[stock]['5minFailSuccess']} </font></td>'
            if 'Fail' in base_dict[stock]['5minFailSuccess']:
                fail_5m = fail_5m + 1
                fail_success_5m_str = f'<td><font color="red">{base_dict[stock]['5minFailSuccess']}</font></td>'
            buySell_15m_str = prepare(base_dict[stock]['15minBuySell'])
            change_15m_str = prepare(base_dict[stock]['15minChange%'])
            fail_success_15m_str = prepare(base_dict[stock]['15minFailSuccess'])
            if 'Success' in base_dict[stock]['15minFailSuccess']:
                succ_15m = succ_15m + 1
                fail_success_15m_str = f'<td><font color="green">{base_dict[stock]['15minFailSuccess']} </font></td>'
            if 'Fail' in base_dict[stock]['15minFailSuccess']:
                fail_15m = fail_15m + 1
                fail_success_15m_str = f'<td><font color="red">{base_dict[stock]['15minFailSuccess']} </font></td>'

            indicators_str = prepare_indicators(additonal_dict[stock])
            table_str = (table_str + "<tr>" + stock_str + buySell_5m_str + change_5m_str + fail_success_5m_str + buySell_15m_str + change_15m_str + fail_success_15m_str +
                         indicators_str + "</tr>")
            # excel_lis= [stock, base_dict[stock]['5minBuySell'], base_dict[stock]['5minChange%'], base_dict[stock]['5minFailSuccess'],
            #          base_dict[stock]['15minBuySell'], base_dict[stock]['15minChange%'], base_dict[stock]['15minFailSuccess'], indicators_str]
            # inser a row in excel sheet

        success_str = "5Min:  <font color='green'>Success:<b>" + str(succ_5m) + "</b></font> / <font color='red'>Fail: <b> " + str(fail_5m) + "</b></font>"
        success_str = success_str + " | ===== | " + "15Min:<font color='green'>Success: <b>" + str(succ_15m) + "</b></font> / <font color='red'>Fail:<b>" + str(fail_15m) + "</b></font>"

        table_str = table_str + "</table>" + "<font style='background-color:white';>" + success_str + "</font><p>"
        multi_table = multi_table + "<p>" + table_str

    html_ending = "</body>  </html>"
    final_html = html_initial + multi_table + html_ending
    filename = f'D:/Trade/Algo-Trade/Morning-Trade.html'

    #del table_str
    del base_dict
    del additonal_dict
    # writing the code into the file
    f = open(filename, 'w')
    f.write(final_html)
    # close the file
    f.close()
    del final_html
    print("Time Difference : ", datetime.datetime.now() - startTime)
    chrome_path = "C:/Program Files/Google/Chrome/Application/chrome.exe %s"
    webbrowser.get(chrome_path).open(filename)

create_HTML()
exit()

def try_fii_dii():
    data_fii_dii = nse.nse_fiidii("SBIN.NS")     # Fetch FII and DII data
    print(data_fii_dii)
