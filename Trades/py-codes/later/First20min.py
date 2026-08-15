import time
import dhanhq
import talib
from dhanhq import DhanContext
import datetime
from datetime import timedelta
import pandas as pd
import talib as ta
#import nsepython as nse
#from nsepython import *
#import yfinance as yf
#import Indication
import logging
import os

from Stock_List import *

import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

# Take first 5 min and 15 min high-low
# Wait till 9:20 am and 9:35 am to see if the price closes above high or below low
# For 5moin candle check if green candle's low is broken or red candle's high is broken.
# For 15min candle, check which way the price is broken.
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
    start_day = today - timedelta(days=71)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        con_obj = dhanhq.dhanhq(dhan_context)
    except Exception as e:
        print("Morning Trade # conn_object #", e)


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

def stock_indicators(data_close:list):
    data_close_np = (pd.Series(data_close)).to_numpy()

    #bb_h, bb_m, bb_l = ta.BBANDS(data_close_np, timeperiod=21, matype=1)  # 0=SMA, 1=EMA, 2=WMA
    RSI = ta.RSI(data_close_np, timeperiod=21)
    RSI_ma = ta.EMA(RSI, timeperiod=14)
    RSI_latest = round(RSI[-1], 2)
    RSI_ma_cross = "RSI cross up" if RSI[-2]<RSI_ma[-2] and RSI[-1]>RSI_ma[-1] else ""
    RSI_ma_cross = "RSI cross down" if RSI[-2]>RSI_ma[-2] and RSI[-1]<RSI_ma[-1] else RSI_ma_cross
    ema_5 = talib.EMA(data_close_np, timeperiod=5)
    ema_10 = talib.EMA(data_close_np, timeperiod=10)
    #ema_21 = bb_m
    ema_21 = talib.EMA(data_close_np, timeperiod=21)
    ema_cross = "5p down 10p" if ema_5[-1]<ema_10[-1] and ema_5[-2]>ema_10[-2] else ""
    ema_cross = "5p up 10p" if ema_5[-1]>ema_10[-1] and ema_5[-2]<ema_10[-2] else ema_cross
    ema_cross = f'{ema_cross}; "10p down 21p"' if ema_10[-1] < ema_21[-1] and ema_10[-2] > ema_10[-2] else ema_cross
    ema_cross = f'{ema_cross}; "10p up 21p"' if ema_10[-1]>ema_21[-1] and ema_10[-2]<ema_10[-2] else ema_cross

    ltp_cross = "LTP cross up EMA_21" if data_close[-2] < ema_21[-2] and data_close[-1]>ema_21[-1] else ""
    ltp_cross = "LTP cross down EMA_21" if data_close[-2] > ema_21[-2] and data_close[-1]<ema_21[-1] else ltp_cross

    roc = get_roc(data_close_np)
    #bb_h_l = round(bb_h[-1], 2)
    #bb_l_l = round(bb_l[-1], 2)

    inter_list = [str(RSI_latest), str(RSI_ma_cross), ema_cross, ltp_cross, roc]

    return inter_list
#End of stock_15m_indicators()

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
    #print("Line 177 : ", symbol, "->", sec_id)
    while True:
        #data_dhan = {}
        if interval == 5 :
            data_dhan = Initial.con_obj.intraday_minute_data(
                sec_id, segment, inst, Initial.end_str, Initial.end_str,interval)
        elif interval == 15:
            start_day = Initial.today - timedelta(days=4)
            data_dhan = Initial.con_obj.intraday_minute_data(
                sec_id, segment, inst, start_day.strftime("%Y-%m-%d"), Initial.end_str,interval)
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
            #print(data_dhan)
            time.sleep(.8)

    return data_yf
# End of data_from_dhan(symbol)

def first_candle_cross():
    current_time = datetime.datetime.now()  # datetime.datetime.now()
    time935 = current_time.replace(hour=9, minute=35, second=00, microsecond=0)
    time940 = current_time.replace(hour=9, minute=40, second=00, microsecond=0)
    if current_time < time935:
        print("Wait till 9:35")
        exit()

    stock_5min = {}
    stock_15min = {}

    all_stocks = today_pre_open + active_stocks

    for stk in all_stocks : #these_stocks :      # yf_NIFTY_250:
        stock = stk.split('.')[0]
        #if stk in today_pre_open:
            #print("Line 191 : Pre-Open Stock", stk)

        data_5m = data_from_dhan(stock, interval=5)
        if data_5m == {} :
            print("No data -> ", stock)
            continue
        fivemin_o, fivemin_h, fivemin_l, fivemin_c = data_5m['open'][0], data_5m['high'][0], data_5m['low'][0], data_5m['close'][0]
        open_h_l = "<font color='red'>Open=High</font>" if fivemin_o == fivemin_h else "<font color='green'>Open=Low</font>" if fivemin_o == fivemin_l else ""
        #fifteenmin_h, fifteenmin_l = max(data_5m['high'][0:2]), min(data_5m['low'][0:2])
        fifteenmin_h  = max([data_5m['high'][0], data_5m['high'][1], data_5m['high'][2]])
        fifteenmin_l  = min([data_5m['low'][0], data_5m['low'][1], data_5m['low'][2]])
        first5min_candle = "Green" if fivemin_c > fivemin_o else "Red" if fivemin_c < fivemin_o else ""
        close_935 = data_5m['close'][3]
        close_940 = data_5m['close'][4] if current_time > time940 else close_935
        if first5min_candle == "Green" and (close_935 < fivemin_l or close_940 < fivemin_l):
            #print("Line 202:", stock, "-> ", close_935, ", ", close_940, "5min Low: ", fivemin_l)
            stock_5min.update({stock:f"{open_h_l}; <font color='red'>5min-Green crossed below</font>"})
        elif first5min_candle == "Red" and (close_935 > fivemin_h or close_940 > fivemin_h):
            #print("Line 205:", stock, "-> ", close_935, ", ", close_940, "5min High: ", fivemin_h)
            stock_5min.update({stock:f"{open_h_l};<font color='green'>5min-Red crossed above</font>"})
        else:
            #stock_5min.update({stock: f"{open_h_l}"})
            print(".", end="")

        if min(close_935, close_940) < fifteenmin_l :
            #print("Line 212:", stock, "->Close935: ", close_935, ", Close940:", close_940, "; 15min Low: ", fifteenmin_l)
            if stock in stock_5min :
                stock_15min.update({stock:f"{stock_5min[stock]}; <font color='red'><b>Price down 15min</b></font>"})
            else :
                stock_15min.update({stock: f"{open_h_l}; <font color='red'><b>Price down 15min</b></font>"})
        elif max(close_935, close_940) > fifteenmin_h :
            #print("Line 218:", stock, "-> Clsoe935:", close_935, ", Close940:", close_940, "; 15min High: ", fifteenmin_h)
            if stock in stock_5min:
                stock_15min.update({stock: f"{stock_5min[stock]}; <font color='green'><b>Price up 15min</b></font>"})
            else :
                stock_15min.update({stock: f"{open_h_l}; <font color='green'><b>Price up 15min</b></font>"})
        else:
            #stock_15min.update({stock: f"{stock_5min[stock]}"})
            print(".", end="")

        final_stocks = {}
        for key in stock_15min.keys() :
            final_stocks.update({key:stock_15min[key]})
        for key in stock_5min.keys() :
            if key not in final_stocks :
                final_stocks.update({key:f'{stock_5min[key]}'})
            #else :
                #final_stocks.update({key:f'{final_stocks[key]}; {stock_5min[key]}'})

        if stock in final_stocks :
            #print("Line 237 : ", stock, "-> ", final_stocks[stock])
            pass

    #print(f"Initial dict - line 239: {dict_stock}")
    #print("Line 241 : ",len(final_stocks))
    return final_stocks

#End of
#first_candle_cross("pre-open")

def morning_trade():
    current_time = datetime.datetime.now()
    time935 = current_time.replace(hour=9, minute=35, second=00, microsecond=0)
    #time1515 = current_time.replace(hour=15, minute=15, second=00, microsecond=0)
    if current_time < time935:
        print("Wait till 9:35")
        exit()

    potn_dict = first_candle_cross()    # {stock:"5min-Green crossed below; Price up 15min"}
    print("Line 256 : ",len(potn_dict))

    dict_html = {}

    for key in potn_dict.keys() :
        if "below" in potn_dict[key]:
            buy_sell = "SELL"
        if "above" in potn_dict[key]:
            buy_sell = "BUY"
        if 'up' in potn_dict[key] :
            buy_sell = "BUY"
        elif 'down' in potn_dict[key] :
            buy_sell = "SELL"
        else :
            buy_sell = buy_sell

        data_15 = data_from_dhan(key, interval=15)
        data_1d = data_from_dhan(key, interval=0)

        #[str(RSI_latest), str(RSI_ma_cross), ema_cross, ltp_cross, roc]
        indic_list_15 = stock_indicators(data_15['close'])
        indic_list_1d = stock_indicators(data_1d['close'])
        all_indic = [potn_dict[key]] + [buy_sell] + indic_list_15 + indic_list_1d
        dict_html.update({key:all_indic})

    return dict_html
# End of
#morning_trade()

def create_HTML():
    startTime = datetime.datetime.now()
    print("\nCurrentime: ", startTime)

    # the html code which will go in the file GFG.html
    # <meta http-equiv="refresh" content="15">
    head = "<html> <head> <title>First20min</title>"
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

    #full_dict = morning_trade()   # stock : [remark, buy_sell, [str(RSI_latest), str(RSI_ma_cross), ema_cross, ltp_cross, roc], [str(RSI_latest), str(RSI_ma_cross), ema_cross, ltp_cross, roc]]

    def prepare_htm(col_data:str):
        fcolor = "black"
        bcolor = "white"
        if 'up' in col_data or 'above' in col_data :    # 5min-Green crossed below;
            fcolor = "green"
        if 'down' in col_data or 'below' in col_data :
            fcolor = "red"
        return_str = f'<td bgcolor={bcolor}><font color={fcolor}>{col_data}</font></td>'
        return return_str

    full_dict = morning_trade()  # stock : [buy_sell, [str(RSI_latest), str(RSI_ma_cross), ema_cross, ltp_cross, roc], [str(RSI_latest), str(RSI_ma_cross), ema_cross, ltp_cross, roc]]

    #list_of_list = [today_pre_open, active_stocks, biman_kite, biman_dhan]
    list_of_list = {'PRE-OPEN':today_pre_open, 'ACTIVE-ACTIVE':active_stocks}   #, 'BIMAN-KITE':biman_kite, 'BIMAN-DHAN':biman_dhan}

    multi_table = ""
    for key, value in list_of_list.items():
        table_str = "<font style='background-color:white'; color='blue'><b>"+key + ": </b></font>" +  '''
                <table bgcolor="white" border="1" width="100%" align="center" cellspacing="0" cellpadding="5">  
                <tr><th>Stock Name</th> <th>Remark</th><th>Buy/Sell</th>
                <th>15min RSI</th><th>15min RSI Cross</th><th>15min EMA Cross</th><th>15min LTP Cross</th>
                <th>1_D RSI</th><th>1_D RSI Cross</th><th>1_D EMA Cross</th><th>1_D LTP Cross</th>
                <th>15min ROC</th><th>1_D ROC</th></tr> 
            '''

        these_stocks = [stk for stk in value]
        # common_stks = [stk for stk in value if value in base_dict.keys()]

        for stk in these_stocks:
            # stock : [remark, buy_sell, [str(RSI_latest), str(RSI_ma_cross), ema_cross, ltp_cross, roc], [str(RSI_latest), str(RSI_ma_cross), ema_cross, ltp_cross, roc]]
            stock = stk.split(".")[0]
            if stock not in full_dict:
                continue
            if full_dict[stock][1] == "SELL":
                symbol = f"<td><font color='red'>{stock}</font></td>"
                remark = f"<td>{full_dict[stock][0]}</td>"
                if 'up' in remark :
                    buy_sell = f"<td><font color='red'><b>{full_dict[stock][1]}</b></font></td>"
                else:
                    buy_sell = f"<td><font color='red'>{full_dict[stock][1]}</font></td>"
            else :
                symbol = f"<td><font color='green'>{stock}</font></td>"
                remark = f"<td>{full_dict[stock][0]}</td>"
                if 'down' in remark :
                    buy_sell = f"<td><font color='green'><b>{full_dict[stock][1]}</b></font></td>"
                else :
                    buy_sell = f"<td><font color='green'>{full_dict[stock][1]}</font></td>"

            if float(full_dict[stock][2]) > 65 :
                RSI_15_htm = f"<td><font color='green'>{full_dict[stock][2]}</td>"
            elif float(full_dict[stock][2]) < 30 :
                RSI_15_htm = f"<td><font color='red'>{full_dict[stock][2]}</td>"
            else :
                RSI_15_htm = f"<td><font color='black'>{full_dict[stock][2]}</td>"

            rsi_15_ma_crs_htm = prepare_htm(str(full_dict[stock][3]))
            ema_15_crs_htm = prepare_htm(str(full_dict[stock][4]))
            ltp_15_crs_htm = prepare_htm(str(full_dict[stock][5]))
            roc_15_htm = prepare_htm(str(full_dict[stock][6]))
            if float(full_dict[stock][7]) > 65 :
                RSI_1d_htm = f"<td><font color='green'>{full_dict[stock][7]}</td>"
            elif float(full_dict[stock][7]) < 30 :
                RSI_1d_htm = f"<td><font color='red'>{full_dict[stock][7]}</td>"
            else :
                RSI_1d_htm = f"<td><font color='black'>{full_dict[stock][7]}</td>"
            rsi_1d_ma_crs_htm = prepare_htm(str(full_dict[stock][8]))
            ema_1d_crs_htm = prepare_htm(str(full_dict[stock][9]))
            ltp_1d_crs_htm = prepare_htm(str(full_dict[stock][10]))
            roc_1d_htm = prepare_htm(str(full_dict[stock][11]))

            # stock : [remark, buy_sell, [str(RSI_latest), str(RSI_ma_cross), ema_cross, ltp_cross, roc], [str(RSI_latest), str(RSI_ma_cross), ema_cross, ltp_cross, roc]]

            table_str = (table_str + "<tr>" + symbol + remark + buy_sell + RSI_15_htm + rsi_15_ma_crs_htm + ema_15_crs_htm + ltp_15_crs_htm +
                         RSI_1d_htm + rsi_1d_ma_crs_htm + ema_1d_crs_htm + ltp_1d_crs_htm + roc_15_htm + roc_1d_htm + "</tr>")
            # excel_lis= [stock, base_dict[stock]['5minBuySell'], base_dict[stock]['5minChange%'], base_dict[stock]['5minFailSuccess'],
            #          base_dict[stock]['15minBuySell'], base_dict[stock]['15minChange%'], base_dict[stock]['15minFailSuccess'], indicators_str]
            # inser a row in excel sheet

        table_str = table_str + "</table>"
        multi_table = multi_table + "<p>" + table_str

    html_ending = "</body>  </html>"
    final_html = html_initial + multi_table + html_ending
    filename = f'D:/Trade/Algo-Trade/First20min.html'

    #del table_str
    del full_dict
    # writing the code into the file
    f = open(filename, 'w')
    f.write(final_html)
    # close the file
    f.close()
    del final_html
    print("Time Difference : ", datetime.datetime.now() - startTime)

create_HTML()
exit()

def try_fii_dii():
    data_fii_dii = nse.nse_fiidii("SBIN.NS")     # Fetch FII and DII data
    print(data_fii_dii)
