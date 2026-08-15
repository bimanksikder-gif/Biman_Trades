#import pandas as pd
import warnings
import nsepython as nse
from nsepython import *
warnings.filterwarnings("ignore", category=FutureWarning)
import yfinance as yf
import Indication
import os
import talib as ta
import webbrowser
#import logging

# Symbol	LastPrice	% Change	Quantity	IEP-NxtOpenPrice	RSI_1D	RSI_15m	LTP_Cross	EMA_Cross
# If pre-open market change is more than 1% or less than -1%, then buy/sell
# Pre-Open Market data gives - LastPrice	% Change	Quantity	IEP-NxtOpenPrice (using nsepython)
# Take stock list from pre-open market data, and get 15min and 1D indicators for each stock (using yfinance)
# Take trade at 9:00 or 9:15 and ride with trailing stop loss
# If time is more than 3:00 pm, then find out success and failure for each stock

def pre_open_data():   # Symbol - LastPrice - % Change - Quantity - IEP
    pre_open_dict = {'Symbol':['LastPrice', '% Change', 'Quantity', 'IEP-NxtOpenPrice']}

    pre_mkt_index = nse_preopen("FO", 'pandas')  # NIFTY, BANKNIFTY, SME, FO, OTHERS, ALL;  type = "raw", "pandas" (default)
    #print(pre_mkt_index.keys())
    for i in range(l := len(pre_mkt_index)):
        # print(pre_mkt_index.iloc[i])
        firstmin_S_F = "-"
        first15min_S_F = "-"
        p_change_str = "-"
        if float(pre_mkt_index.iloc[i]['marketCap']) < 20000000000:
            continue
        if float(pre_mkt_index.iloc[i]['pChange']) < 1 and float(pre_mkt_index.iloc[i]['pChange']) > -1:
            continue
        else:
            last_price = float(pre_mkt_index.iloc[i]['lastPrice'])
            p_change = float(pre_mkt_index.iloc[i]['pChange'])
            qty = float(pre_mkt_index.iloc[i]['finalQuantity'])
            iep = float(pre_mkt_index.iloc[i]['iep'])
            if p_change > 1:
                p_change_str = f'<font color="green"><b>{p_change:.2f}%</b></font>'
            else:
                p_change_str = f'<font color="red">{p_change:.2f}%</font>'

            inter_lst = [last_price, p_change_str, qty, iep]
            pre_open_dict.update({pre_mkt_index.iloc[i]['symbol']:inter_lst})

    del pre_mkt_index
    #print(pre_open_dict)
    return pre_open_dict  # {'Symbol':['LastPrice', '% Change', 'Quantity', 'IEP-NxtOpenPrice']}
#End of
#pre_open_data()

def success_fail():
    """
    Analyzes stock performance to classify it as success or failure based on predefined
    conditions. Assesses the stock's price changes at specific time intervals and compares
    them against recommended thresholds.
    """

    now = datetime.datetime.now()
    time1515 = now.replace(hour=15, minute=15, second=0, microsecond=0)

    succ_fail = "-"   # Success - EndDay:0.76 / DayHigh:0.91
    if now < time1515:
        return succ_fail

    required_dict = pre_open_data()
    final_dict = required_dict
    required_dict.pop('Symbol')
    stock_list = [item+".NS" for item in required_dict]
    price_change = []
    data = yf.download(stock_list, period="1d", interval="5m", rounding=True, ignore_tz=True)
    data.dropna(inplace=True)
    count_fail = 0
    count_success = 0


# end of success_fail()

def coloring_text(value:str):
    if 'up' in value:
        return f'<font color="green">{value}</font>'
    elif 'down' in value:
        return f'<font color="red">{value}</font>'
    else:
        return value

def market_data():    # Daily data with current market data
    stock_dict = pre_open_data()
    stock_dict['Symbol'] = stock_dict['Symbol'] + ['RSI_1D', 'RSI_15m', 'LTP_Cross', 'EMA_Cross']
    #print(stock_dict)

    stock_lst = stock_dict.keys()
    stock_lst = [item+".NS" for item in stock_lst]
    stock_lst.pop(0)
    #del stock_lst[0]
    #print(stock_lst)
    #exit()
    data_daily = yf.download(stock_lst, period="60d", interval="1d", rounding=True, ignore_tz=True)
    data_daily.dropna(inplace=True)
    data_15min = yf.download(stock_lst, period="5d", interval="15m", rounding=True, ignore_tz=True)
    data_15min.dropna(inplace=True)

    for item in stock_lst:
        close_1d = (pd.Series(data_daily["Close"][item].values)).to_numpy()
        #print(item, " :-Close 1D : \n", close_1d)
        #exit()
        close_15min = (pd.Series(data_15min["Close"][item].values)).to_numpy()
        '''
        if len(close_1d) < 11 or len(close_15min) < 11 :
            print(f'No data for {item}')
            continue
        '''
        #print(f'{item}', end="")
        RSI_1d_s = ta.RSI(close_1d, timeperiod=14)
        RSI_1d_MA = ta.EMA(RSI_1d_s, timeperiod=14)
        #RSI_1d, RSI_chng_1d, RSI_ma_cross_1d = Indication.RSI_indicator(close_1d)
        RSI_1d = round(RSI_1d_s[-1],2)
        RSI_ma_cross_1d = "RSI_1d crossed up MA" if RSI_1d_s[-1] > RSI_1d_MA[-1] and RSI_1d_s[-2] < RSI_1d_MA[-2] else "-"
        RSI_ma_cross_1d = "RSI_1d crossed down MA" if RSI_1d_s[-1] < RSI_1d_MA[-1] and RSI_1d_s[-2] > RSI_1d_MA[-2] else RSI_ma_cross_1d
        RSI_15_s = ta.RSI(close_15min, timeperiod=14)
        RSI_15_MA = ta.EMA(RSI_15_s, timeperiod=14)
        RSI_15m = round(RSI_1d_s[-1], 2)
        # RSI_15m, RSI_chng_15m, RSI_ma_cross_15m = Indication.RSI_indicator(close_15min)
        RSI_ma_cross_15m = "RSI_1d crossed up MA" if RSI_15_s[-1] > RSI_15_MA[-1] and RSI_1d_s[-2] < RSI_15_MA[-2] else "-"
        RSI_ma_cross_15m = "RSI_1d crossed down MA" if RSI_15_s[-1] < RSI_15_MA[-1] and RSI_1d_s[-2] > RSI_15_MA[-2] else RSI_ma_cross_15m

        ema_5p, ema_10p, ema_20p, ema_50, ema_200, ltp_crs_1d, ema_crs_1d = Indication.ema_crossed(close_1d)
        ema_5p, ema_10p, ema_20p, ema_50, ema_200, ltp_crs_15m, ema_crs_15m = Indication.ema_crossed(close_15min)

        RSI_1d_str = str(round(RSI_1d,2)) + "; " + coloring_text(RSI_ma_cross_1d)
        RSI_15m_str = str(round(RSI_15m,2)) + "; " + coloring_text(RSI_ma_cross_15m)
        #RSI_1d_str = f'{RSI_1d:.2f} - 1D; {RSI_15m:.2f} - 15m '
        ema_crs_1d_str = coloring_text(ema_crs_1d+"_1D")
        ema_crs_15m_str = coloring_text(ema_crs_15m+"_15m")
        ltp_crs_1d_str = coloring_text(ltp_crs_1d+"_1D")
        ltp_crs_15m_str = coloring_text(ltp_crs_15m+"_15m")

        ema_crs_str = ema_crs_1d_str + " ; " + ema_crs_15m_str
        ltp_crs_str = ltp_crs_1d_str + " ; " + ltp_crs_15m_str

        stock_dict[item.split(".")[0]] = stock_dict[item.split(".")[0]] + [RSI_1d_str, RSI_15m_str, ltp_crs_str, ema_crs_str]

    #print(stock_dict)
    del data_daily
    del data_15min
    del stock_lst

    return  stock_dict   # {'Symbol':['LastPrice', '% Change', 'Quantity', 'IEP-NxtOpenPrice'] + ['RSI_1D', 'RSI_15m', 'LTP_Cross', 'EMA_Cross']}
    #exit()
#End of
#market_data()

def html_table(table:dict) :     # input_dict = {'Symbol':[value1, value2, value3, value4, value5]} ;   values can be as many as you want
    stk_list = [key+".NS" for key in table.keys()]
    stock_list = [key for key in table.keys()]
    yf_list = "', '".join(stk_list[1:])
    yf_list = "'" + yf_list + "'"
    a_lst = ', '.join(stock_list[1:])
    full_path = "<p style='background-color:white';><font color='red' size='5'><b>py " + os.path.abspath(__file__) + "</b></font></p>"
    print("This list is for Stock_List file : ", stk_list)
    print(*stock_list[1:], sep=", ")
    pre_table = f'<p><p>{full_path} <p><p>{yf_list} <p><p>{a_lst} <p><p>'
    table_whole = pre_table + "<table bgcolor=\'white\' border=\'1\' width=\'100%\' align=\'center\' cellspacing=\'0\' cellpadding=\'5\'>"
    for key, value in table.items() :
        #print("Symbol :", key, " -Values:", value)
        #continue
        if key == "Symbol" :
            table_whole = table_whole + (f'<tr><th>{key}</th><th>{value[0]}</th><th>{value[1]}</th><th>{value[2]}</th><th>{value[3]}</th>'
                                         f'<th>{value[4]}</th><th>{value[5]}</th><th>{value[6]}</th><th>{value[7]}</th></tr>')
        else:
            table_whole = table_whole + (f' <tr><td>{key}</td><td>{value[0]}</td><td>{value[1]}</td><td>{value[2]}</td><td>{value[3]}</td>'
                                         f'<td>{value[4]}</td><td>{value[5]}</td><td>{value[6]}</td><td>{value[7]}</td></tr>')

    table_whole = table_whole + "</table>"
    return table_whole

def create_HTML():
    startTime = time.time()
    currenttime = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    print("\nPre-Open Market # Currentime: ", currenttime)

    # the html code which will go in the file GFG.html
    # <meta http-equiv="refresh" content="15">
    head = "<html> <head> <title>Pre-Open-Market</title>"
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
        <h2>Pre-Open Market Data</h2> 
        <p><p>
        <p bgcolor="white"> This fetches pre-open market data and shows those stocks which are up/down 1% and have market cap > 200 crores.
        <p>Latest Run on = <b>''' + str(currenttime) + '''</b>
        <p>
    '''
    table_str = html_table(market_data())
    #print(table_str)
    #exit()
    html_ending = "</table>    </body>  </html>"
    final_html = html_initial + table_str + html_ending
    filename = f'D:/Trade/Algo-Trade/Biman_CodeBase/Pre-Open-Market.html'

    del table_str
    # writing the code into the file
    f = open(filename, 'w')
    f.write(final_html)
    # close the file
    f.close()
    del final_html
    print("Time Difference : ", time.time() - startTime)
    chrome_path = "C:/Program Files/Google/Chrome/Application/chrome.exe %s"
    webbrowser.get(chrome_path).open(filename)
create_HTML()
exit()

def try_fii_dii():
    data_fii_dii = nse.nse_fiidii("SBIN.NS")     # Fetch FII and DII data
    print(data_fii_dii)
