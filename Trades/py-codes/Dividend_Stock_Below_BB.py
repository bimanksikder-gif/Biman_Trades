# import datetime
from datetime import timedelta
import yfinance as yf
from Stock_List import *
import pandas as pd
#import xlwings
import dhanhq
from dhanhq import DhanContext
import webbrowser
import datetime
import os
import Make_HTML
import psycopg2

import sys
sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")
import config

'''
This is to find out which stock's[dividend yielding] price is below previous BB_L.

This is daily task as a trader`.
'''

client_code = config.Biman.DHAN_CLIENT_ID
token_id = config.Biman.DHAN_ACCESS_TOKEN

class Initial:
    today = datetime.datetime.now()
    predayfor5min = (today - timedelta(days=4)).strftime("%Y-%m-%d")
    predayfor15min = (today - timedelta(days=6)).strftime("%Y-%m-%d")
    predayfor60min = (today - timedelta(days=10)).strftime("%Y-%m-%d")
    start_day = today - timedelta(days=71)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        con_obj = dhanhq.dhanhq(dhan_context)

    except Exception as e:
        print("Dividend_Stock # conn_object #", e)
# End of Initial Class

DB_CONFIG = config.DB_CONFIG
def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def pre_day_indicators(symbol:str):
    query1 = f"""
        SELECT symbol, bb_l, rsi_30
        FROM stock_indicators
        WHERE symbol = '{symbol}'
    """

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query1)
            columns = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
        return pd.DataFrame(rows, columns=columns)
    finally:
        conn.close()

# End of  pre_day_indicators()


def stock_price_blow_BB() :
    curenttime = datetime.datetime.now()    # 2025-12-10 21:38:00.975373

    all_stocks = dividend_stocks.keys()
    stock_list = [item+".NS" for item in all_stocks]
    sec_ids_int = [int(item) for item in dividend_stocks.values()]
    #print(sec_ids_int)
    data = yf.Tickers(stock_list)
    # open, high, low, close = 0.0, 0.0, 0.0, 0.0
    bb_list, div_list = [], []

    final_dict = {'Stock':['Stock'], 'Remarks':['Remarks'], 'Div_Date':["Ex Div Date"]}

    for stk in stock_list:
        stock = stk.split(".")[0]
        
        print(".", end="")
        try :
            #close = data.tickers[stk].info['regularMarketPrice']
            low = data.tickers[stk].info['regularMarketDayLow']
            #high = data.tickers[stock].info['regularMarketDayHigh']
            #open = data.tickers[stk].info['regularMarketOpen']
            #open_open = data.tickers[stk].info['open']
            if data.tickers[stk].info['exDividendDate'] != 0:
                exdivdate = data.tickers[stk].info['exDividendDate']
                exdiv_date = datetime.datetime.fromtimestamp(exdivdate)#.strftime('%Y-%m-%d')
            else :
                print("No Ex Div Date for ", stock, "Date: ", data.tickers[stk].info['exDividendDate'])
                exdiv_date = curenttime

        except Exception as e:
            print("\nLine 226:",stock, "->", e)
            continue

        indic_dict = pre_day_indicators(symbol=stock)
        pre_bb_l = float(indic_dict['bb_l'][0])
        #pre_bb_h = indic_dict[stock]['BB_H']
        rsi_30 = float(indic_dict['rsi_30'][0])

        # if low > pre_bb_l and curenttime > exdiv_date :
        #     print(".", end="")
        #     continue
        remarks = ""
        if low <= pre_bb_l :
            bb_list = bb_list + [stock]
            remarks = "Low below BB_L"
            #print(f"\n{stock} -> Close below BB_L : Price:{close}; Low:{low}; Prev_BB_L:{pre_bb_l}")
        if low > pre_bb_l and low < float(rsi_30) :
            remarks = "Low between RSI and BB_L"

        div_date = ""
        if curenttime <= exdiv_date :
            div_list = div_list + [stock]
            div_date = str(exdiv_date.strftime('%Y-%B-%d'))
            print(f"\n{stock} -> Ex-Div date : {exdiv_date}")

        final_dict['Stock'].append(stock)
        final_dict['Remarks'].append(remarks)
        final_dict['Div_Date'].append(f"{div_date}")

        '''
        rngused = ws.used_range
        #rngused.api.Sort
        rngused.api.Sort(Key1=ws.range("B2").api, Key2=ws.range("C2").api, Key3=ws.range("A2").api, Order1=2, Order2=2, Header=1, Orientation=1)
        '''
    # print("\n Stocks below BB_L : \n",*bb_list, sep=", ")
    # print("\n Stocks Future Div date  : \n",*div_list, sep=", ")

    py_file_name = os.path.abspath(__file__)
    html_file = "D:/Trade/Algo-Trade/Django-app/trade_venv1/Biman_Trades/Trades/templates/Dividend_Stocks.html"
    title = "Dividend Stocks"
    descrp1 = "This is to find out Dividend yielding stocks near buy price"
    descrp2 = "If recent low is below BB_L or between RSI_30 and BB_L"
    #create_html(dict_for_html: dict, html_file: str, py_file="", title="", dscrp1="", dscrp2="", cpr_str="")
    Make_HTML.create_html(dict_for_html=final_dict, html_file=html_file, py_file=py_file_name, title=title, dscrp1 = descrp1, dscrp2 = descrp2)
    chrome_path = "C:/Program Files/Google/Chrome/Application/chrome.exe %s"
    webbrowser.get(chrome_path).open(html_file)

# End of  stock_price_blow_BB()

stock_price_blow_BB()
