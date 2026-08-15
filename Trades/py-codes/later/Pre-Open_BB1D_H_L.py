import yfinance as yf
from Stock_List import *
import pandas as pd
import datetime
import os
import webbrowser
#import xlwings

'''
Pre-requisite : Execute Stock_Preday-Indicators_Excel.py before 8:44 am.
Then, execute this one after 9:08 am, but before 9:14 am.
1. This is part of a below strategy
    a) Find out which stock has opened 3% above or below BB_H or BB_L
    b) There is a possibility that those stocks will revive till 1% within first 30-45 minutes.
So, prepare the BB and other parameters in an excel on previous day; before 8:45 am.  -> this program is preparing this excel file.
While opening the market at 9:15, check which stocks have opened above or below. -> Need to create that program which will read excel that is prepared via this program.

This is daily task as a trader`.
'''

def pre_day_indicators():
    indicator_dict = {}
    #read_from_file = f"D:/Trade/Algo-Trade/CodeBase/Stocks_Indicators.xlsx"
    read_from_file = f"D:/Trade/Algo-Trade/CodeBase/Stocks_Indicators.csv"
    #indicators_df = pd.read_excel(read_from_file)
    # ['Symbol', 'Open', 'High', 'Low', 'Close', '1D BB_H', '1D BB_L', 'Last_Day_Change', '2D_Change','RSI_30', 'RSI', 'ROC','5m BB_H', '5m BB_L']

    indicators_df = pd.read_csv(read_from_file)
    for i in range(0, len(indicators_df['Symbol'])) :
        indicator_dict.update({indicators_df['Symbol'].iloc[i] : {
            'Open':float(indicators_df['Open'].iloc[i]),
            'High':float(indicators_df['High'].iloc[i]),
            'Low':float(indicators_df['Low'].iloc[i]),
            'Close': float(indicators_df['Close'].iloc[i]),
            'BB_H': float(indicators_df['1D_BB_H'].iloc[i]),
            'BB_L': float(indicators_df['1D_BB_L'].iloc[i]),
            'Last_Day_Change': float(indicators_df['Last_Day_Change'].iloc[i]),
            '2D_Change': indicators_df['2D_Change'].iloc[i],
            'RSI_30': float(indicators_df['RSI_30'].iloc[i]),
            'RSI': indicators_df['RSI'].iloc[i],
            'ROC': indicators_df['ROC'].iloc[i],
            '5mBB_H': indicators_df['5m_BB_H'].iloc[i],
            '5mBB_L': indicators_df['5m_BB_L'].iloc[i]
        }})

    return indicator_dict
# End of  pre_day_indicators()

def pre_candle_type(preday_chng_percentage:float):
    if preday_chng_percentage > 3:
        #print("Line 42 : Preday change:", preday_chng_percentage)
        preday_candle = "Big Green"
    elif preday_chng_percentage > 0 and preday_chng_percentage < 0.3:
        preday_candle = "Small Green"
    elif preday_chng_percentage < -3:
        preday_candle = "Big Red"
    elif preday_chng_percentage < 0 and preday_chng_percentage > -0.3:
        preday_candle = "Small Red"
    elif preday_chng_percentage == 0:
        preday_candle = "Doji"
    else:
        preday_candle = "-"

    return  preday_candle
# End of pre_candle_type()

def pre_market_open() :
    indic_dict = pre_day_indicators()

    #write_to_file = f"D:/Trade/Algo-Trade/CodeBase/Pre_Market_data.xlsx"
    '''
    wb_c = xlwings.Book()
    wb_c.save(write_to_file)
    wb_c.close()
    wb = xlwings.Book(write_to_file)
    ws = wb.sheets['Sheet1']
    ws.range(f"A{1}:J{1}").value = ['Symbol', 'Buy / Sell', 'Open Price', 'Open 1D BB %', 'Open 5m BB %', 'Price Position', 'Pre Candle', 'Pre Candle Chng %', 'Pre BB_H', 'Pre BB_L']
    ws.range(f"A{1}:L{1}").font.bold = True
    ws.range(f"A{1}:L{1}").color = (173, 216, 230)
    '''
    # ['Symbol', 'Open', 'High', 'Low', 'Close', 'BB_H', 'BB_L', 'Last_Day_Change', '2D_Change','RSI_30', 'RSI', 'ROC','5mBB_H', '5mBB_L']
    full_dict_csv = {'Symbol':[], 'Buy_Sell':[], 'Open_Price':[], 'Open_1D_BB%':[], 'Open_5m_BB%':[], 'Open_H_L':[],
                     'Price_Position':[], 'Pre_Candle':[], 'Pre_Close_BB':[],'Pre_Candle_Chng%':[],
                     '2D_Change':[], 'Pre_BB_H':[], 'Pre_BB_L':[], 'Order_str':[], 'Rev_order':[]}
    #stock_list = yf_NIFTY_250
    all_stocks = yf_NIFTY_250
    #all_stocks = yf_NIFTY_NEXT_100
    stock_list = all_stocks
    #all_stocks = indic_dict.keys()
    #stock_list = [item + ".NS" for item in all_stocks]

    #stock_list = list(set(all_stocks))

    data = yf.Tickers(stock_list)
    open, high, low, close = 0.0, 0.0, 0.0, 0.0

    str_for_order = ""
    str_rev_order = ""
    i = 2
    j=0
    for stk in stock_list:
        stock = stk.split(".")[0]
        #print(".", end="")
        try :
            #close = data.tickers[stock].info['regularMarketPrice']
            low = data.tickers[stk].info['regularMarketDayLow']
            high = data.tickers[stk].info['regularMarketDayHigh']
            open = data.tickers[stk].info['regularMarketOpen']
            #open_open = data.tickers[stk].info['open']
            #print ("Line 73",stock, "-> open price :", open, "Open_Open:", open_open)

        except Exception as e:
            print("\nLine 101:",stock, "->", e)
            continue

        if stock not in indic_dict.keys():
            print("No Pre-day data for ", stock)
            continue
        pre_bb_h = indic_dict[stock]['BB_H']
        pre_bb_l = indic_dict[stock]['BB_L']
        bb5_h = indic_dict[stock]['5mBB_H']
        bb5_l = indic_dict[stock]['5mBB_L']
        #print("Line 108 : ", stock, "->", open, pre_bb_h, pre_bb_l, bb5_h, bb5_l)
        open_bb_diff = (open - pre_bb_h) if open > pre_bb_h else 0.0
        open_bb_diff = (open - pre_bb_l) if open < pre_bb_l else open_bb_diff
        open_bb_perc = round((open_bb_diff / open) * 100,2) if open !=0 else 0.0

        open_bb5_diff = (open - bb5_h) if open > bb5_h else 0.0
        open_bb5_diff = (open - bb5_l) if open < bb5_l else open_bb5_diff
        open_bb5_perc = round((open_bb5_diff / open) * 100,2) if open != 0 else 0.0

        open_h_l = "Open=High" if open == high else "Open=Low" if open == low else ""

        if open_bb_perc < 2.5  and open_bb_perc > -2.5 : # and open_h_l=="":
            j = j+1
            if j%50 == 0 :
                print(j,"-")
            else :
                print("-",end="")
            continue

        buy_sell = "-"
        buy_sell_rev = "-"
        pre_open = indic_dict[stock]['Open']
        pre_high = indic_dict[stock]['High']
        pre_low = indic_dict[stock]['Low']
        pre_close = indic_dict[stock]['Close']

        preday_chng_perc = (pre_close - pre_open) / pre_open * 100
        pre_candle = pre_candle_type(preday_chng_perc)
        last_2d_change = indic_dict[stock]['2D_Change']
        pre_close_bb = "Close Above BB_H" if pre_close > pre_bb_h else "Close Below BB_L" if pre_close < pre_bb_l else ""
        pre_close_bb = "High Above BB_H" if pre_high > pre_bb_h and pre_close < pre_bb_h else pre_close_bb
        pre_close_bb = "Low Below BB_L" if pre_low < pre_bb_l and pre_close > pre_bb_l else pre_close_bb

        price_pos = "Within Body"
        if open > pre_high :
            price_pos = "Above High"
            #ws.range(f"F{i}").color = (255, 0, 0)   # Red
            #ws.range(f"F{i}").font.color = (255, 255, 255)  # white
        if open < pre_high and open > max(pre_open, pre_close):
            price_pos = "Above Body"
        if open > pre_low and open < min(pre_open, pre_close):
            price_pos = "Below Body"
        if open < pre_low:
            price_pos = "Blow Low"
            #ws.range(f"F{i}").color = (0, 100, 0)   # Green
            #ws.range(f"F{i}").font.color = (255, 255, 255)  # white

        if open_bb_perc > 2.5 or open_h_l == "Open=High" or price_pos == "Above High":
            buy_sell = "SELL"
            buy_sell_rev = "BUY"
            #ws.range(f"B{i}").font.color = (255, 0, 0)   # Red
        if open_bb_perc < -2.5 or open_h_l == "Open=Low" or price_pos == "Blow Low":
            buy_sell = "BUY"
            buy_sell_rev = "SELL"
            #ws.range(f"B{i}").font.color = (0, 100, 0)  # Dark Green

        fund = float(20000)
        qty = int(fund * 5 / open)
        tsl = float(0.05) if open<200 else float(0.1)
        tsl = float(0.25) if open>400 else float(0.5) if open>1000 else float(1.0) if open>3500 else tsl
        target = bb5_l if buy_sell == "SELL" else bb5_h
        target_rev = open*1.015 if buy_sell_rev=="BUY" else open*0.985
        target = round(target / 0.05, 0) * 0.05
        target_rev = round(target_rev / 0.05, 0) * 0.05
        sl = open  * 0.998 if buy_sell == "BUY" else open * 1.002
        sl_rev = open  * 0.998 if buy_sell_rev == "BUY" else open * 1.002
        sl = round(sl / 0.05, 0) * 0.05
        sl_rev = round(sl_rev / 0.05, 0) * 0.05
        this_order = f"'{stock}':['{buy_sell}', {round(target, 2)}, {round(sl, 2)}, {tsl}, {qty}],"
        rev_order = f"'{stock}':['{buy_sell_rev}', {round(target_rev, 2)}, {round(sl_rev, 2)}, {tsl}, {qty}],"
        str_for_order = str_for_order + this_order
        str_rev_order = str_rev_order + rev_order

        print("Order Str :", this_order)

        #'HAL':['BUY', float(4490), float(4410), float(10), int(25)],
        #print(f'{stock}->{buy_sell} -> D_BB:{open_bb_perc} - 5min_BB:{open_bb5_perc} -  {price_pos} - {pre_candle}; {str_for_order}')
        #row_to_insert = [stock, buy_sell, open, open_bb_perc, open_bb5_perc, price_pos, pre_candle, round(preday_chng_perc,2), pre_bb_h, pre_bb_l, str_for_order]
        #final_stock_dict.update({stock: row_to_insert})
        #ws.range(f"A{i}:P{i}").value = row_to_insert
        # {'Symbol':[], 'Buy_Sell':[], 'Open_Price':[], 'Open_1D_BB%':[], 'Open_5m_BB%':[], 'Price_Position':[],
        #                   'Pre_Candle':[],'Pre_Close_BB':[],'Pre_Candle_Chng%':[], 'Pre_BB_H':[], 'Pre_BB_L':[],'Buy_Sell_str':[]}
        full_dict_csv['Symbol'].append(stock)
        full_dict_csv['Buy_Sell'].append(buy_sell)
        full_dict_csv['Open_Price'].append(open)
        full_dict_csv['Open_1D_BB%'].append(open_bb_perc)
        full_dict_csv['Open_5m_BB%'].append(open_bb5_perc)
        full_dict_csv['Open_H_L'].append(open_h_l)
        full_dict_csv['Price_Position'].append(price_pos)
        full_dict_csv['Pre_Candle'].append(pre_candle)
        full_dict_csv['Pre_Close_BB'].append(pre_close_bb)
        full_dict_csv['Pre_Candle_Chng%'].append(round(preday_chng_perc,2))
        full_dict_csv['2D_Change'].append(last_2d_change)
        full_dict_csv['Pre_BB_H'].append(pre_bb_h)
        full_dict_csv['Pre_BB_L'].append(pre_bb_l)
        #full_dict_csv['Order_str'].append("Pore")
        full_dict_csv['Order_str'].append(this_order)
        full_dict_csv['Rev_order'].append(this_order)

        '''
        rngused = ws.used_range
        #rngused.api.Sort
        rngused.api.Sort(Key1=ws.range("B2").api, Key2=ws.range("C2").api, Key3=ws.range("A2").api, Order1=2, Order2=2, Header=1, Orientation=1)
        '''
        # 'Symbol', 'Buy_Sell', 'Open_Price', 'Open_1D_BB%', 'Open_5m_BB%','Open_H_L', 'Price_Position', 'Pre_Candle', 'Pre_Candle_Chng%', 'Pre_BB_H', 'Pre_BB_L', 'Order_str'

        i = i + 1
        j=j+1
        print("#", end="")
        #if i % 18 == 0:
          #  print("\n", end="")

    if len(full_dict_csv['Open_Price']) > 0 :
        #full_dict_csv['Order_str'][-1] = str_for_order
        #print("\nLine 200: Dict_Length : ",)
        print("\nLine 236: Orders : \n",str_for_order)
        print("\nLine 237: Reverse Orders : \n",str_rev_order)
        data_df = pd.DataFrame(full_dict_csv)  # , index=[0])
        write_to_file = f"D:/Trade/Algo-Trade/CodeBase/Pre_Market_data.csv"
        data_df.to_csv(write_to_file, mode='w')
        print(*full_dict_csv['Symbol'], sep=",")
        #del data_df, full_dict_csv
    print("Total : ", j)

    #ws.autofit()
    #wb.save()
    return full_dict_csv, str_for_order

#pre_market_open()

def create_html():
    startTime = datetime.datetime.now()
    print("\nCurrentime: ", startTime)
    kajer_dict, order_str = pre_market_open()

    # the html code which will go in the file GFG.html
    # <meta http-equiv="refresh" content="15">
    head = "<html> <head> <title>Pre-Open_BB1D_H_L</title>"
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
            <h2>Opens below/above BB_L/BB_H</h2> 
            <p><p>
            <p>Latest Run on = <b>""" + str(startTime) + """</b>
            <p style='background-color:white';> This should be executed before 9:10 am, this takes around 4 minutes of time.</p>
            <p style='background-color:white';> This shows Pre-Market stocks which will open significantly low(below BB_L) or high(above BB_H) at 9:15 am.</p>
            <p style='background-color:white';><font color="blue">If open price is lower/higher than previous day Daily_BB_L or Daily_BB_H, there is a chance of reversal in first 5 mins</font> <p><p>
            <p><p>"""
    full_path = "<p style='background-color:white';><font color='red' size='5'><b>py " + os.path.abspath(__file__) + "</b></font></p>"
    html_initial = html_initial + full_path

    table_str = "<font style='background-color:white'; color='blue'><b>" + "</b></font>" + '''
            <table bgcolor="white" border="1" width="100%" align="center" cellspacing="0" cellpadding="5">  
            <tr><th>Stock Name</th> <th>Buy_Sell</th><th>Open Price</th><th>Open Price Vs 1D_BB</th><th>Open Price Vs 5m_BB</th>
            <th>Open H L</th><th>Open Price Vs Previous Candle</th><th>Pre-Close Vs 1D_BB</th>
            <th>Last 2D Change%</th><th>Previous Candle Change%</th><th>Previous Candle</th><th>Pre-day BB_H</th><th>Pre-day BB_L</th><th>Order String</th></tr> '''
    # 'Symbol', 'Buy_Sell', 'Open_Price', 'Open_1D_BB%', 'Open_5m_BB%','Open_H_L', 'Price_Position', 'Pre_Candle', 'Pre_Close_BB','Pre_Candle_Chng%', 'Pre_BB_H', 'Pre_BB_L', 'Order_str'
    bb_h_l_stk = []
    bb_h_l_order = ""
    rev_order_str = ""
    table_rows = ""
    for i in range(0, len(kajer_dict['Symbol'])):
        prc_pos_font = "green" if kajer_dict['Price_Position'][i]=="Below Low" else "red" if kajer_dict['Price_Position'][i]=="Above High" else "black"
        buy_sell_font = "red"
        order_font = "red"
        if kajer_dict['Buy_Sell'][i] == "BUY" :
            buy_sell_font = "green"
            order_font = 'green'
        o_h_l_font = "red" if kajer_dict['Open_H_L'][i] == "Open=High" else "green" if kajer_dict['Open_H_L'][i] == "Open=Low" else "black"
        #pre_close_font = ""
        if kajer_dict['Pre_Close_BB'][i] == 'Close Above BB_H' or kajer_dict['Pre_Close_BB'][i] == 'High Above BB_H':
            pre_close_font = "red"
        elif kajer_dict['Pre_Close_BB'][i] == 'Close Below BB_L' or kajer_dict['Pre_Close_BB'][i] == 'Low Below BB_L':
            pre_close_font = "green"
        else:
            pre_close_font = "black"
        table_rows = table_rows + "<tr>"
        table_rows = table_rows + f"<td> <font color='{buy_sell_font}'>{kajer_dict['Symbol'][i]} </font></td>"
        table_rows = table_rows + f"<td> <font color='{buy_sell_font}'>{kajer_dict['Buy_Sell'][i]} </font></td>"
        table_rows = table_rows + f"<td> {kajer_dict['Open_Price'][i]} </td>"
        table_rows = table_rows + f"<td> {kajer_dict['Open_1D_BB%'][i]} </td>"
        table_rows = table_rows + f"<td> {kajer_dict['Open_5m_BB%'][i]} </td>"
        table_rows = table_rows + f"<td> <font color='{o_h_l_font}'> {kajer_dict['Open_H_L'][i]} </font></td>"
        table_rows = table_rows + f"<td> <font color='{prc_pos_font}'> {kajer_dict['Price_Position'][i]} </font></td>"
        table_rows = table_rows + f"<td> <font color='{pre_close_font}'> {kajer_dict['Pre_Close_BB'][i]} </font></td>"
        table_rows = table_rows + f"<td> {kajer_dict['2D_Change'][i]} </td>"
        table_rows = table_rows + f"<td> {kajer_dict['Pre_Candle_Chng%'][i]} </td>"
        table_rows = table_rows + f"<td> {kajer_dict['Pre_Candle'][i]} </td>"
        table_rows = table_rows + f"<td> {kajer_dict['Pre_BB_H'][i]} </td>"
        table_rows = table_rows + f"<td> {kajer_dict['Pre_BB_L'][i]} </td>"
        table_rows = table_rows + f"<td> <font color='{order_font}'> {kajer_dict['Order_str'][i]} </font></td>"
        table_rows = table_rows + "</tr>"
        #print("Line 310 : ", table_rows)
        if kajer_dict['Price_Position'][i] == "Above High" or kajer_dict['Price_Position'][i] == "Below Low":
            bb_h_l_stk = bb_h_l_stk + [kajer_dict['Symbol'][i]]
            bb_h_l_order = bb_h_l_order + str(kajer_dict['Order_str'][i])
            rev_order_str = rev_order_str + str(kajer_dict['Rev_order'][i])

    table_str = table_str + table_rows + "</table>" + "<p><p>"
    final_stock_list = ', '.join(str(item) for item in kajer_dict['Symbol'][0:])
    bb_h_l_stock = ', '.join(str(item) for item in bb_h_l_stk)
    bb_h_l_stock_html = "<p style='background-color:white';><font color='black' size=4><b>Above BB_H / Below BB_L Stocks : " + bb_h_l_stock + "</b></font></p>"
    bb_h_l_order_html = "<p style='background-color:white';><font color='black' size=4><b>Above BB_H / Below BB_L Orders : " + bb_h_l_order + "</b></font></p>"
    rev_order_html = "<p style='background-color:white';><font color='black' size=4><b>Reverse Orders : " + rev_order_str + "</b></font></p>"
    order_to_add = "<p style='background-color:white';><font color='blue' size=4>" + order_str + "</font></p>"
    str_to_add = "<p style='background-color:white';><font color='blue' size=4>" + final_stock_list + "</font></p>"
    html_ending = bb_h_l_stock_html + "<p><p>" + bb_h_l_order_html + "<p><p>" + rev_order_html + "<p><p>" +str_to_add + "<p><p>" + order_to_add + "</body>  </html>"
    final_html = html_initial + table_str + html_ending
    html_file = f"D:/Trade/Algo-Trade/CodeBase/Pre-Open_BB1D_H_L.html"
    print("\n Above BB_H / Below BB_L : ", bb_h_l_stock)
    print(bb_h_l_order)

    # writing the code into the file
    f = open(html_file, 'w')
    f.write(final_html)
    # close the file
    f.close()
    del final_html, kajer_dict
    print("Time Difference : ", datetime.datetime.now() - startTime)
    chrome_path = "C:/Program Files/Google/Chrome/Application/chrome.exe %s"
    webbrowser.get(chrome_path).open(html_file)

create_html()

