import time
import dhanhq
from dhanhq import DhanContext
import datetime
from datetime import datetime, timedelta
import talib
import pandas as pd
import numpy as np
#import Indication
#import yfinance as yf
from Stock_List import *
import os
import webbrowser
import logging
import warnings
import config

warnings.filterwarnings("ignore", category=FutureWarning)

# logging.basicConfig(filename='./Log/BTST.log', level=logging.INFO, filemode='a', format='%(asctime)s - %(levelname)s - %(message)s')

'''  --------------  BTST  Strategy  -----------------
1. Check after 3 pm
2. Today candle should be green; close>open
3. Stock is in uptrend in 1D, 1H and 15min candle
4. RSI_21 > 55 and RSI_21 < 75
5. Any break-out kind of situation on 15min chart
6. 3 to 1:15 candle must be green and volume should be increasing > more than Volume_MA
7. CCI-Commodity Channel Index; Length-14, CCI>110
8. Stochastic; K-5, D-1, smoths-3, Upper-55

Book profit of 1% to 1.5%.
SL - low between 2:30 and 3:00 pm OR 0.80% OR low of 3pm candle of 15min.
Check NSE sentiment as well.
a) Check last 3 candles of 15min; volume and price should be increasing. Volume is more important than price.
'''

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMjQyMjA4LCJpYXQiOjE3NjExNTU4MDgsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.NNuT9FVT0K-nGgxHp9UsiAsPf1A3-0wlBhz05EzcEjRaihVrKcjmqU7IKbPlpGUsQYMJhXJOSGZxjk5fst9Ajg'
#token_id = Dhan_access.token_id
token_id = config.Biman.DHAN_ACCESS_TOKEN

html_file = "D:/Trade/Algo-Trade/Django-app/trade_venv1/Biman_Trades/Trades/templates/BTST.html"

class Initial:
    today = datetime.now()
    start_day = today - timedelta(days=71)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.now().strftime("%Y-%m-%d")

    try:
        ## connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        # connection_object = dhanhq.dhanhq(cconfig.DHAN_ACCESS_TOKEN
        dhan_context = DhanContext(client_code, token_id)
        con_obj = dhanhq.dhanhq(dhan_context)
    except Exception as e:
        print("Morning Trade # conn_object #", e)


DHAN_CLIENT_ID = config.Biman.DHAN_CLIENT_ID
DHAN_ACCESS_TOKEN = config.Biman.DHAN_ACCESS_TOKEN


def nse_CPR():
    def cpr_perc(high: float, low: float, close: float):
        pivot = (high + low + close) / 3
        bottom_central = (high + low) / 2
        top_central = 2 * pivot - bottom_central

        top_to_bottom_diff = top_central - bottom_central
        range_perc = (top_to_bottom_diff / close) * 100

        return f'{round(range_perc, 2)}%; {round(top_to_bottom_diff, 2)}'

    time.sleep(.5)
    pre_whole = Initial.con_obj.historical_daily_data('13', 'IDX_I', 'INDEX', Initial.start_str, Initial.end_str)
    pre_data = pre_whole['data']
    pre_high = pre_data['high'][-1]
    pre_low = pre_data['low'][-1]
    pre_close = pre_data['close'][-1]

    intra_data = Initial.con_obj.intraday_minute_data('13', 'IDX_I', 'INDEX', Initial.end_str, Initial.end_str, 15)
    only_data = intra_data['data']

    # print(only_data.keys())
    # print(only_data)

    # if only_data['high'] != []:
    if only_data != {}:
        high = max(only_data['high'][0:])  # [-1]
        low = min(only_data['low'][0:])  # [-1]
        close = only_data['close'][-1]
    else:
        high = pre_high
        low = pre_low
        close = pre_close

    result_patha = {}
    result_patha.update({'Today-CPR':f' # {cpr_perc(high, low, close)};\nToday: High-Close={round(high - close, 2)}; Close-Low={round(close - low, 2)}'})
    result_patha.update({'Yesterday-CPR':f' # {cpr_perc(pre_data['high'][-1], pre_data['low'][-1], pre_data['close'][-1])}'})
    result_patha.update({'Yesterday-1-CPR':f' # {cpr_perc(pre_data['high'][-2], pre_data['low'][-2], pre_data['close'][-2])}'})
    result_patha.update({'Yesterday-2-CPR':f' # {cpr_perc(pre_data['high'][-3], pre_data['low'][-3], pre_data['close'][-3])}'})

    print(result_patha)

    return result_patha

def create_html(dict_for_html:dict):
    cpr_dict = nse_CPR()
    cpr_str = f'Yesterday-2-CPR:{cpr_dict["Yesterday-2-CPR"]}; Yesterday-1-CPR:{cpr_dict["Yesterday-1-CPR"]}; '
    cpr_str = cpr_str + f'Yesterday-CPR:{cpr_dict["Yesterday-CPR"]}\nToday-CPR:{cpr_dict["Today-CPR"]}'
    f = open('D:/Trade/Algo-Trade/Django-app/trade_venv1/Biman_Trades/Trades/html/BTST.html', 'w')

    # the html code which will go in the file GFG.html
    # <meta http-equiv="refresh" content="15">
    current_time = datetime.now()

    html_initial = """<html> 
    <head> 
    <title>Stock-BTST</title> 
      <style>
        table, th, td {
        border: 1px solid black;
        border-collapse: collapse;
        }
        body {
            background-image: url('D:/Photos/Bibhu/D5200/DSC_0531.jpg');
            background-repeat: no-repeat;
            background-attachment: fixed;
            background-size: 100% 100%;
        }
        </style>
    </head> 
    <body> 
    <h2>BTST-Stock</h2> 
    
    <p>Potential BTST[Buy Today Sell Tomorrow] Stocks.
    <p>Latest Run on = <b>""" + str(current_time) + "<p style='background-color:white';><font color='black'>" + cpr_str + """</p></b>
    <p>L_High means Latest High
    <p>---------- This one more accurate ------------
    <p bgcolor="white"> <font color="blue">Last three 15min volume>Volume_MA, Close>Open, CCI[14-period]><b>110</b>, RSI[9-period]>65, Stochastic[K-5,D-1,Smooth-3]>55 
    </font><p>
    <table bgcolor="white">  <tr>   
    <th onclick="sortTable(0)">Stock Name</th> 
    <th onclick="sortTable(1)">LTP</th>
    <th onclick="sortTable(2)">Day Move%</th>  
    <th onclick="sortTable(3)">15min_RSI</th>  
    <th onclick="sortTable(4)">1D_RSI</th> <th>3 Day move</th> 
    <th onclick="sortTable(5)">1D_BB Indicator</th> 
    <th onclick="sortTable(6)">15min_CCI</th> 
    <th onclick="sortTable(7)">15min_STOCH</th> 
    <th onclick="sortTable(8)">1D_Threshold</th>
    <th onclick="sortTable(9)">1D RSI MA Str</th>
    <th onclick="sortTable(10)">LTP cross EMA</th>
    </tr>
    """
    full_path = "<p style='background-color:white';><font color='red' size='5'><b>py " + os.path.abspath(__file__) + "</b></font></p>"
    html_initial = html_initial + full_path
    html_table = ""
    #print("BTST # Create_html # List-Length= ", len(lst))

    #while i < len(lst) :
    for key in dict_for_html.keys():
        # [float(latest_close), float(day_candle), float(d_15min_CCI), float(stochK), float(d_15min_RSI), float(threshold)]
        # [last_3d_move_str, rsi_ma_str, RSI_str, bb_indicator, ltp_crs_ema]
        stock_name = f'<td> {key} </td>'
        latest_close_str = f'<td>{dict_for_html[key][0]}</td>'
        day_candle_str = f'<td>{dict_for_html[key][1]}</td>'
        d_15min_CCI_str = f'<td>{dict_for_html[key][2]}</td>'
        stochK_str = f'<td>{dict_for_html[key][3]}</td>'
        d_15min_RSI_str = f'<td>{dict_for_html[key][4]}</td>'
        threshold_str = f'<td>{dict_for_html[key][5]}</td>'
        last_3d_move_str = f'<td>{dict_for_html[key][6]}</td>'
        pre_to_day_change = f'<td>{dict_for_html[key][7]}</td>'
        RSI_str = f'<td>{dict_for_html[key][8]}</td>'
        bb_indicator_str = f'<td>{dict_for_html[key][9]}</td>'
        ltp_crs_str = f'<td>{dict_for_html[key][10]}</td>'

        html_table = (html_table + "<tr>" + stock_name+ latest_close_str + day_candle_str + d_15min_RSI_str + RSI_str +
                      last_3d_move_str + bb_indicator_str + d_15min_CCI_str + stochK_str +  threshold_str + pre_to_day_change +
                    ltp_crs_str +
                      "</tr>\n")

    html_ending = """
    </table>
    </body> 
    </html> 
    """
    final_html = html_initial + html_table + html_ending
    # writing the code into the file
    f.write(final_html)
    # close the file
    f.close()

def data_from_dhan(symbol:str, interval:int):  # 15=15min, 60=1h and 0=daily chart
    #"13", "IDX_I", "INDEX"
    #"13", "NSE_EQ", "EQUITY"
    data_yf = {}
    sec_id = ""
    segment = ""
    inst=""
    if symbol in all_indexs_yf_dhan.keys() :
        segment = "IDX_I"
        inst = "INDEX"
        sec_id = all_indexs_yf_dhan[symbol][-1]
    elif symbol in NIFTY_500_Dhan.keys():
        segment = "NSE_EQ"
        inst = "EQUITY"
        sec_id = NIFTY_500_Dhan[symbol]
    else:
        print(f'Line 142 : Secid not found for {symbol}')
        exit()

    while True:
        #data_dhan = {}
        if interval == 15 :
            data_dhan = Initial.con_obj.intraday_minute_data(
                sec_id, segment, inst, Initial.end_str, Initial.end_str,interval)
        elif interval == 60:
            start_day = Initial.today - timedelta(days=7)
            data_dhan = Initial.con_obj.intraday_minute_data(
                sec_id, segment, inst, start_day.strftime("%Y-%m-%d"), Initial.end_str,interval)
        elif interval == 0 : # int 0 for daily chart
            start_day = Initial.today - timedelta(days=71)
            data_dhan = Initial.con_obj.historical_daily_data(
                sec_id, segment, inst, start_day.strftime("%Y-%m-%d"), Initial.end_str)
        else:
            data_dhan = {}

        if data_dhan.get('status') == 'success':
            return data_dhan['data']
        elif (data_dhan['remarks']['error_type'] == 'Invalid_Authentication'):
            print(f'Pattern_Dhan # Dhan API link has expired - get new Token_id')
            exit()
        elif(data_dhan['remarks']['error_type'] == 'Input_Exception'):
            print(symbol, " :->: ", data_dhan['remarks']['error_type'])
            break
        else:
            #print(f'Pattern_Dhan # Retrying getting data for {symbol}, {sec_id} -> {data_dhan['remarks']['error_type']}...')
            print("!", end="")
            time.sleep(.8)

    return data_yf
# End of data_from_dhan(symbol)

def day_stats(base:dict):
    final_dict = base     # [float(latest_close), float(day_candle), float(d_15min_CCI), float(stochK), float(d_15min_RSI), float(threshold)]
    # base = Last three 15min volume>Volume_MA, Close>Open, CCI[14-period]>110, RSI[9-period]>65, Stochastic[K-5,D-1,Smooth-3]>55
    stk_lst = list(base.keys())

    #data_1d = yf.download(stk_lst, period='47d', interval='1d', rounding=True, ignore_tz=True)
    #data_1d.dropna(inplace=True)

    for stock in stk_lst:
        data_1d = data_from_dhan(stock.split(".")[0], 0)  # 15=15min, 60=1h and 0=daily chart

        close_array = np.array(data_1d['close']) #.values.tolist())
        last_last_day_move = round((data_1d['close'][-3] - data_1d['open'][-3]) / data_1d['close'][-3] * 100, 2)
        last_day_move = round((data_1d['close'][-2] - data_1d['open'][-2]) / data_1d['close'][-2] * 100, 2)
        to_day_move = round((data_1d['close'][-1] - data_1d['open'][-1]) / data_1d['close'][-1] * 100, 2)

        if(last_last_day_move > 0):
            last_last_day_move_str = f'<b><font color="green">{last_last_day_move}%</font></b>'
        else:
            last_last_day_move_str = f'<font color="red">{last_last_day_move}%</font>'
        if last_day_move > 0:
            last_day_move_str = f'<b><font color="green">{last_day_move}%</font></b>'
        else:
            last_day_move_str = f'<font color="red">{last_day_move}%</font>'
        if to_day_move > 0:
            to_day_move_str = f'<b><font color="green">{to_day_move}%</font></b>'
        else:
            to_day_move_str = f'<font color="red">{to_day_move}%</font>'
        last_3d_move_str = f'3D->{last_last_day_move_str}; 2D->{last_day_move_str}; 1D->{to_day_move_str}'

        threshhold = ((data_1d['high'][-1] - data_1d['close'][-1])/data_1d['close'][-1])*100
        threshhold = round(threshhold,2)
        if threshhold > 0.987:
            threshhold_str = f'<b><font color="green">{threshhold}%</font></b>'
        else:
            threshhold_str = f'<b><font color="red">{threshhold}%</font></b>'

        RSI = talib.RSI(close_array, timeperiod=21)
        rsi_ma = talib.MA(RSI, timeperiod=21)
        rsi_ma_str = "RSI Above ma" if RSI[-1] > rsi_ma[-1] else "RSI Below ma" if RSI[-1] < rsi_ma[-1] else "-"
        if RSI[-1] > 65:
            RSI_str = f'<b><font color="green">{round(RSI[-1],2)} </font></b>'
        else:
            RSI_str = f'{round(RSI[-1],2)}'

        bb_upper, bb_middle, bb_lower = talib.BBANDS(close_array, timeperiod=21, matype=1)   # 0=SMA, 1=EMA, 2=WMA
        bb_indicator = "LTP up BB_H" if close_array[-1] > bb_upper[-1] else ""
        bb_indicator = "LTP down BB_L" if close_array[-1] < bb_middle[-1] else bb_indicator
        if close_array[-1] > bb_middle[-1] and close_array[-1] < bb_upper[-1]:
            bb_indicator = f'<font color="green">LTP between BB_M and BB_H</font>'
        ltp_crs_ema = "LTP up 21EMA" if data_1d['close'][-1] > bb_middle[-1] and data_1d['open'][-1] < bb_middle[-1] else ""
        ltp_crs_ema = "LTP down 21EMA" if data_1d['close'][-1] < bb_middle[-1] and data_1d['open'][-1] > bb_middle[-1] else ltp_crs_ema

        inter_lst = [last_3d_move_str, rsi_ma_str, RSI_str, bb_indicator, ltp_crs_ema]
        final_dict[stock] = final_dict[stock] + inter_lst

    #print(final_dict)
    return final_dict

# End of
# day_stats()

# Last three 15min volume>Volume_MA, Close>Open, CCI[14-period]>110, RSI[9-period]>65, Stochastic[K-5,D-1,Smooth-3]>55
# Stock Name	Day Change%	Threshold %	Pre_Close	Pre_High	Pre_Low	LTP	L_High	15min_RSI	15min_CCI	15min_STOCH	Current_CPR	Prev_CPR
def btst():
    currenttime = datetime.now()   #datetime.datetime.now()
    time915 = currenttime.replace(hour=9, minute=15, second=0, microsecond=0)
    preday_915 = time915 - timedelta(days=1)
    logging.info("9:15 time to be used as key: %s", time915)
    if currenttime < time915:
        print("This script cannot run before 9:30 AM IST.")
        time915 = preday_915
        #exit()
    print("\nBTST ## Currentime: ", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    base_dict = {}

    for stk in yf_NIFTY_250:
        stock = stk.split(".")[0]
        data_15m = data_from_dhan(stock, 15)   # 15=15min, 60=1h and 0=daily chart
        idx915 = 0

        if data_15m['open']==[]:
            print("Line 301 : No 15min data for ", stock)
            continue

        open_915 = data_15m['open'][idx915]
        latest_close = data_15m['close'][-1]
        if (latest_close < open_915) or (latest_close <  max(data_15m['open'][-5:])) :
            print("-", end="")
            continue
        ###--- Day candle is green and latest 15min chart is in uptrend   ---###
        #volume_15_ma = round(np.mean(data_15m['volume'][0:]), 2)

        volume_15_ma = talib.SMA(np.array(data_15m['volume']), timeperiod=14)
        if len(volume_15_ma) < 2 :
            print(stock, "Etar 15 min volume ne i keno")
            continue
        if data_15m['volume'][-1] < volume_15_ma[-1] or data_15m['volume'][-2] < volume_15_ma[-2]:
            continue     ###--- Latest volumes are more than volume_ma

        data_1d = data_from_dhan(stock, 0)  # 15=15min, 60=1h and 0=daily chart
        if data_1d['open']==[]:
            print("Line 321 : No 1_D data for ", stock)
            continue

        if (latest_close <  max(data_1d['open'][-5:])):
            continue                       ###--- Daily chart is in uptrend; latest close > last 9 open   ---###
        data_1d_close = data_1d['close'] + [data_15m['close'][-1]]  # .tolist())  #.values.tolist())

        RSI_1d_series = (talib.RSI(np.array(data_1d_close), timeperiod=14))
        RSI_1d = round(RSI_1d_series[-1], 2)
        if RSI_1d < 55 or RSI_1d > 75:
            continue         ###--- RSI of Daily candle chart in between 55 and 75   ---###

        data_60 = data_from_dhan(stock, 60)
        if data_1d['close']==[]:
            print("Line 294 : No 60min data for ", stock)
            continue
        if (latest_close <  max(data_60['open'][-5:])):
            continue                       ###--- 60min chart is in uptrend; latest close > last 5 open   ---###

        data_15m_close = np.array(data_15m['close']) #.tolist())  #.values.tolist())
        data_15m_high = np.array(data_15m['high']) #.tolist()) #.values.tolist())
        data_15m_low = np.array(data_15m['low']) #.tolist())   #.values.tolist())
        day_candle = round((latest_close - open_915)/open_915,2)*100

        threshold = round((data_15m_high[-1] - data_15m_close[-1]) / data_15m_close[-1]*100, 2)

        d_15min_RSI = round((talib.RSI(data_15m_close, timeperiod=20))[-1], 2)
        d_15min_CCI = round((talib.CCI(data_15m_high, data_15m_low, data_15m_close, timeperiod=14))[-1], 2)
        slowk, slowd = talib.STOCH(
            data_15m_high, data_15m_low, data_15m_close,
            fastk_period=5,  # lookback period
            slowk_period=3,  # %K smoothing
            slowk_matype=0,  # MA type (0 = SMA)
            slowd_period=3,  # %D smoothing
            slowd_matype=0  # MA type (0 = SMA)
        )
        stochK = round(slowk[-1], 2)

        inter_lst = []

        if d_15min_RSI > 65 and d_15min_CCI > 110 and stochK > 55 and data_15m['volume'][-1] > volume_15_ma[-1]:
            inter_lst = [float(latest_close), float(day_candle), float(d_15min_CCI), float(stochK), float(d_15min_RSI), float(threshold)]
            base_dict.update({stock: inter_lst})

        # RSI_1d_ma = talib.MA(RSI_1d_series, timeperiod=14)
        # ema_1d = talib.EMA(np.array(data_1d_close), timeperiod=21)

    #print(f"{stock} - {d_15min_RSI} - CCI:{d_15min_CCI} - STOCH:{stochK} #-# {day_candle}%  - VolumeMA:{volume_15_ma}")
    #print(base_dict)
    if len(base_dict) == 0:
        print("No stocks found")
        print("\nBTST ## TimeDiff= ", datetime.now() - currenttime)

    final_dict = day_stats(base_dict)
    #print(final_dict)
    
    create_html(final_dict)
    print("\nBTST ## TimeDiff= ", datetime.now()-currenttime)
    html_file = "D:/Trade/Algo-Trade/Django-app/trade_venv1/Biman_Trades/Trades/html/BTST.html"
    chrome_path = "C:/Program Files/Google/Chrome/Application/chrome.exe %s"
    webbrowser.get(chrome_path).open(html_file)

btst()
# nse_CPR()
#create_html()
