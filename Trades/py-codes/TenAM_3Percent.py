'''
1. Check at 10 am for all the stocks, whichever has moved more than 3% , keep them in watch list.
2. Keep them watching and wait for any price action pattern to be formed.
3. When it is formed then take trade accroding to the price action.
'''

import dhanhq
from dhanhq import DhanContext
#import yfinance as yf
import pandas as pd
import datetime
from datetime import timedelta
import time
from Stock_List import *
import talib as ta
import Indication
import logging
import webbrowser

logging.basicConfig(level=logging.INFO, filename='D:/Trade/Algo-Trade/CodeBase/Log/TenAM_3Percent.log', filemode='a', format='%(asctime)s - %(levelname)s - %(message)s')

import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

class Initial:
    today = datetime.datetime.now()
    start_day = today - timedelta(days=35)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    client_code = "1101185795"
    #token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMTE2NDIzLCJpYXQiOjE3NjEwMzAwMjMsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.SPgvvhMXWjvpSFA-rKj26TKOdVNI2WmNo4IdDFIZ0PW6WWl0g2ypmNpd3HK6p7paZ6KCMM9R3c_VUfpwEqpJdw'
    token_id = Dhan_access.token_id
    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        con_obj = dhanhq.dhanhq(dhan_context)
    except Exception as e:
        print("Morning Trade # conn_object #", e)

all_stocks = today_pre_open+ active_stocks + biman_kite + biman_dhan + yf_NIFTY_250
stock_list = list(set(all_stocks))

#stock_list = ["TATAMOTORS.NS", "TATASTEEL.NS", "HDFCBANK.NS", "ICICIBANK.NS"]#, "SBIN.NS", "RELIANCE.NS", "INFY.NS", "TCS.NS"]


def indicators_calculation(data:list):
    #data_close_np = (pd.Series(data['close'])).to_numpy()
    data_close_np = pd.Series(data).to_numpy()

    bb_h, bb_m, bb_l = ta.BBANDS(data_close_np, timeperiod=21)
    RSI, RSI_chng, RSI_ma_cross = Indication.RSI_indicator((data_close_np))
    ema_5p, ema_10p, ema_20p, ema_50, ema_200, ltp_crs, ema_crs = Indication.ema_crossed(data_close_np)
    #roc = round(ta.ROC(data_close_np, timeperiod=14),2)
    roc = ta.ROC(data_close_np, timeperiod=14)

    RSI_r = round(RSI, 2)
    bb_h = round(bb_h[-1], 2)
    bb_l = round(bb_l[-1], 2)

    inter_list = [str(RSI_r), RSI_ma_cross, ema_crs, ltp_crs, round(roc[-1],2), str(bb_h), str(bb_l)]
    return inter_list
# end of indicators_calculation()

def ten_am_3():
    time10 = Initial.today.replace(hour=10, minute=0, second=0, microsecond=0)
    time945 = Initial.today.replace(hour=9, minute=45, second=0, microsecond=0)
    time1530 = Initial.today.replace(hour=15, minute=30, second=0, microsecond=0)
    idx945 = int((min(Initial.today, time1530) - time945).total_seconds()/900)

    if Initial.today < time10 :
        print("Current time is before 10:00 AM. Exiting data fetch.")
        exit()

    init_dict = {}

    for stock in stock_list:
        secid = NIFTY_500_Dhan[stock.split(".")[0]]
        while True:
            intra_data = Initial.con_obj.intraday_minute_data(secid, "NSE_EQ", "EQUITY", Initial.start_str, Initial.end_str, 15)
            if intra_data.get('status') == 'success':
                print(".", end='', flush=True)
                break
            else:
                #print(f"Retrying data fetch for {stock} - {secid}")
                print(".", end='', flush=True)
                time.sleep(.8)

        kajer_data = intra_data['data']
        #idxTime = datetime.datetime.fromtimestamp(kajer_data['timestamp'][-idx945])
        #print(f"\nStock: {stock}, Index:{idx945}, 10AM Time: {idxTime}, 9:15AM Close: {kajer_data['close'][-idx945-2]}")
        #print(f"9:15AM Low: {kajer_data['low'][-idx945-2]}, 10AM Close: {kajer_data['close'][-idx945]}")
        #exit()
        #logging.debug(f"945 Index:{idx945},  10am Index Time :{idxTime}")
        if kajer_data['close'] == [] :
            print(f'No data for {stock}')
            continue
        perchg = (kajer_data['close'][-idx945] - kajer_data['open'][-idx945 - 2]) / kajer_data['open'][-idx945 - 2] * 100
        if perchg < 2.75:
            logging.info(f"{stock}-> 9:45_Open:{kajer_data['open'][-idx945-2]},  10am_Close:{kajer_data['close'][-idx945]},  PerChange: {round(perchg,2)}")
            continue
        if perchg >= 2.75:
            print(f"{stock} has moved more than 3% by 10 AM.")
            logging.info(f"{stock}->  --------------   PerChange: {round(perchg,2)}")
            indicator_lst = indicators_calculation(kajer_data['close'][0:idx945])       # [str(RSI_r), RSI_ma_cross, ema_crs, ltp_crs, roc, str(bb_h), str(bb_l)]
            RSI_15str = str(indicator_lst[0]) + "; " + indicator_lst[1]
            init_dict.update({stock: {'perChg':perchg, 'RSI_15': RSI_15str, 'EMA_Crs': indicator_lst[2], 'LTP_Crs': indicator_lst[3]}})

        df = pd.DataFrame(kajer_data)
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s', origin='unix', utc=True).dt.tz_convert('Asia/Kolkata')
        df.set_index('timestamp', inplace=True)
        data_rs = df.resample('D').agg({'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last', 'volume': 'sum'})
        data_rs.dropna(inplace=True)
        indi_1d = indicators_calculation(data_rs['close'])               # [str(RSI_r), RSI_ma_cross, ema_crs, ltp_crs, roc, str(bb_h), str(bb_l)]
        RSI_1dstr = str(indi_1d[0]) + "; " + indi_1d[1]
        init_dict[stock].update({'RSI_1D': RSI_1dstr, 'EMA_Crs_1D': indi_1d[2], 'LTP_Crs_1D': indi_1d[3], 'ROC_14_1D': indi_1d[4]})

    #print(init_dict)
    return init_dict

# end of ten_am_3()


def create_HTML():
    startTime = datetime.datetime.now()
    print("\nCurrentime: ", startTime)

    # the html code which will go in the file GFG.html
    # <meta http-equiv="refresh" content="15">
    head = "<html> <head> <title>10AM 3%</title>"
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
        <h2>Breakout at 9:20 and 9:35</h2> 
        <p>
        <p style='background-color:white';> This shows if any stocks grows 3% till 10am</p>
        <p style='background-color:white';> Keep those stocks in watchlist and wait for any price-action pattern to form and take trade accordingly</p>
        <p><p>'''

    def prepare(col_data:str):
        fcolor = "black"
        bcolor = "white"
        if 'up' in col_data or 'BUY' in col_data or '-' not in col_data :
            fcolor = "green"
        if 'down' in col_data or 'SELL' in col_data or '-' in col_data :
            fcolor = "red"
        return_str = f'<td bgcolor={bcolor}><font color={fcolor}>{col_data}</font></td>'
        return return_str

    base_dict  = ten_am_3()
    # {stock: {'perChg':perchg, 'RSI_15': , 'EMA_Crs': , 'LTP_Crs': , 'RSI_1D': , 'EMA_Crs_1D': , 'LTP_Crs_1D': , 'ROC_14_1D': }}
    list_of_list = {'PRE-OPEN':today_pre_open, 'ACTIVE-ACTIVE':active_stocks, 'BIMAN-KITE':biman_kite, 'BIMAN-DHAN':biman_dhan, 'OTHERS':yf_NIFTY_250}

    multi_table = ""
    for key, value in list_of_list.items():
        # common_stks = [stk for stk in value if value in base_dict.keys()]
        table_str = "<font style='background-color:white'; color='blue'><b>"+key + ": </b></font>" +  '''
                <table bgcolor="white" border="1" width="100%" align="center" cellspacing="0" cellpadding="5">  
                <tr><th>Stock Name</th> <th>Chg %</th><th>15min RSI</th><th>15min EMA_crs</th><th>15minLTP_crs</th><th>1D RSI</th><th>1D EMA_Crs</th>
                <th>1D LTP_Crs</th><th>1D ROC</th></tr> 
            '''
        potn_stock = base_dict.keys()
        #print("Line 169 : potn_stock:", potn_stock)

        common_stock = [item for item in potn_stock if item+".NS" in value]
        if len(common_stock) == 0:
            print("Line 178 : Length of common_stock:", len(common_stock))
            continue

        # {stock: {'perChg':perchg, 'RSI_15': , 'EMA_Crs': , 'LTP_Crs': , 'RSI_1D': , 'EMA_Crs_1D': , 'LTP_Crs_1D': , 'ROC_14_1D': }}
        for stock in common_stock:
            stock_str = prepare(stock.split(".")[0])
            perChange = prepare(base_dict[stock]['perChg'])
            rsi15 = prepare(base_dict[stock]['RSI_15'])
            ema_crs15 = prepare(base_dict[stock]['EMA_Crs'])
            ltp_crs15 = prepare(base_dict[stock]['LTP_Crs'])
            rsi1d = prepare(base_dict[stock]['RSI_1D'])
            ema_crs1d = prepare(base_dict[stock]['EMA_Crs_1D'])
            ltp_crs1d = prepare(base_dict[stock]['LTP_Crs_1D'])
            roc_14_1d = prepare(base_dict[stock]['ROC_14_1D'])
            if base_dict[stock]['ROC_14_1D'] >= 4.5:
                roc_14_1d = f'<td bgcolor="green"><font color="white">{base_dict[stock]['ROC_14_1D']}</font></td>'

            table_str = (table_str + "<tr>" + stock_str + perChange + rsi15 + ema_crs15 + ltp_crs15 + rsi1d + ema_crs1d + ltp_crs1d + roc_14_1d + "</tr>")
            base_dict.pop(stock)

        table_str = table_str + "</table>" + "<p>"
        multi_table = multi_table + "<p>" + table_str

    html_ending = "</body>  </html>"
    final_html = html_initial + multi_table + html_ending
    filename = f'D:/Trade/Algo-Trade/10AM-3Percent.html'

    #del table_str
    del base_dict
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