import yfinance as yf
#from Stock_List import *
import pandas as pd
import xlwings

'''
Pre-requisite : Execute Stock_Preday-Indicators_Excel.py before 8:50 am. Check whether it is giving correct data or previous day data.
Then, execute this one after 9:08 am, but before 9:14 am.
1. This is part of a below strategy
    a) Find out which stock has opened 2% above or below BB_H or BB_L of 5min candle. Higher the difference, better the opportunity.
    b) There is a possibility that those stocks will revive till 1% within first 30-45 minutes.
So, prepare the BB and other parameters in an excel on previous day; before 8:45 am.  -> this program is preparing this excel file containing BB_H and BB_L of both 1D and 5min candles.
Run this program after 9:08 but before 9:15 to find out which will open where, below previous day BB_L or above BB_H of 5 min candle.
Take profit target at recent BB_L(for BUY trade) or BB_H(for SELL trade) of 5min candle. SL would be little less/above than open pirce.

This is daily task as a trader`.
'''

def pre_day_indicators():
    indicator_dict = {}
    read_from_file = f"D:/Trade/Algo-Trade/CodeBase/Stocks_Indicators.xlsx"
    indicators_df = pd.read_excel(read_from_file)
    for i in range(0, len(indicators_df['Symbol'])) :
        indicator_dict.update({indicators_df['Symbol'].iloc[i] : {
            'Open':float(indicators_df['Open'].iloc[i]),
            'High':float(indicators_df['High'].iloc[i]),
            'Low':float(indicators_df['Low'].iloc[i]),
            'Close': float(indicators_df['Close'].iloc[i]),
            'BB_H': float(indicators_df['1D BB_H'].iloc[i]),
            'BB_L': float(indicators_df['1D BB_L'].iloc[i]),
            'RSI_30': float(indicators_df['RSI_30'].iloc[i]),
            'RSI': indicators_df['RSI'].iloc[i],
            'ROC': indicators_df['ROC'].iloc[i],
            '5mBB_H': indicators_df['5m BB_H'].iloc[i],
            '5mBB_L': indicators_df['5m BB_L'].iloc[i]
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

    write_to_file = f"D:/Trade/Algo-Trade/CodeBase/Pre_Market_BB5m_H_L.xlsx"
    wb_c = xlwings.Book()
    wb_c.save(write_to_file)
    wb_c.close()
    wb = xlwings.Book(write_to_file)
    ws = wb.sheets['Sheet1']
    ws.range(f"A{1}:J{1}").value = ['Symbol', 'Buy / Sell', 'Open Price', 'Open 5m_BB %', 'Open 1D_BB %', 'PreDay-Close 1D-BB', 'Price Position', 'Pre Candle', 'Pre Candle Chng %']
    ws.range(f"A{1}:L{1}").font.bold = True
    ws.range(f"A{1}:L{1}").color = (173, 216, 230)

    #stock_list = yf_NIFTY_250
    all_stocks = indic_dict.keys()
    #stock_list = list(set(all_stocks))
    stock_list = [item+".NS" for item in all_stocks]

    data = yf.Tickers(stock_list)
    open, high, low, close = 0.0, 0.0, 0.0, 0.0

    str_for_order = ""
    i = 2
    for stk in stock_list:
        stock = stk.split(".")[0]
        print(".", end="")
        try :
            #close = data.tickers[stock].info['regularMarketPrice']
            #low = data.tickers[stock].info['regularMarketDayLow']
            #high = data.tickers[stock].info['regularMarketDayHigh']
            open = data.tickers[stk].info['regularMarketOpen']
            #open_open = data.tickers[stk].info['open']
            #print ("Line 73",stock, "-> open price :", open, "Open_Open:", open_open)
        except Exception as e:
            print("\nLine 90:",stock, "->", e)
            continue

        pre_bb_h = indic_dict[stock]['BB_H']
        pre_bb_l = indic_dict[stock]['BB_L']
        bb5_h = indic_dict[stock]['5mBB_H']
        bb5_l = indic_dict[stock]['5mBB_L']
        open_bb1d_diff = (open - pre_bb_h) if open > pre_bb_h else 0.0
        open_bb1d_diff = (open - pre_bb_l) if open < pre_bb_l else open_bb1d_diff
        open_bb1d_perc = round((open_bb1d_diff / open) * 100,2) if open !=0 else 0.0

        open_bb5_diff = (open - bb5_h) if open > bb5_h else 0.0
        open_bb5_diff = (open - bb5_l) if open < bb5_l else open_bb5_diff
        open_bb5_perc = round((open_bb5_diff / open) * 100,2) if open != 0 else 0.0

        if open_bb5_perc < 2  and open_bb5_perc > -2 :
            continue

        buy_sell = "-"
        pre_open = indic_dict[stock]['Open']
        pre_high = indic_dict[stock]['High']
        pre_low = indic_dict[stock]['Low']
        pre_close = indic_dict[stock]['Close']
        preday_close_BB = "Pre Close above BB1D_H" if pre_close > pre_bb_h else "Pre Close below BB1D_L" if pre_close < pre_bb_l else "-"

        preday_chng_perc = (pre_close - pre_open) / pre_open * 100
        pre_candle = pre_candle_type(preday_chng_perc)

        price_pos = "Within Body"
        if open > pre_high :
            price_pos = "Above High"
            ws.range(f"G{i}").color = (255, 0, 0)   # Red
            ws.range(f"G{i}").font.color = (255, 255, 255)  # white
        if open < pre_high and open > max(pre_open, pre_close):
            price_pos = "Above Body"
        if open > pre_low and open < min(pre_open, pre_close):
            price_pos = "Below Body"
        if open < pre_low:
            price_pos = "Blow Low"
            ws.range(f"G{i}").color = (0, 100, 0)   # Green
            ws.range(f"G{i}").font.color = (255, 255, 255)  # white

        if open_bb5_perc > 1.8 :
            buy_sell = "SELL"
            ws.range(f"B{i}").font.color = (255, 0, 0)
        if open_bb5_perc < -1.8 :
            buy_sell = "BUY"
            ws.range(f"B{i}").font.color = (0, 100, 0)
        ws.range(f"B{i}").font.bold = True

        str_for_order = ""
        fund = float(20000)
        tsl = float(0.05) if open < 200 else float(0.1)
        tsl = float(0.25) if open > 300 else tsl
        qty = int(fund * 5 / open)
        target = bb5_h if buy_sell == "SELL" else bb5_l
        target = round(target / 0.05, 0) * 0.05
        sl = open * 0.9975 if buy_sell == "BUY" else open * 1.0025
        sl = round(sl / 0.05, 0) * 0.05
        str_for_order = str_for_order + f"'{stock}':['{buy_sell}', {round(target, 2)}, {round(sl, 2)}, {tsl}, {qty}],"
        print("Order Str :", str_for_order)

        #'HAL':['BUY', float(4490), float(4410), float(10), int(25)],
        #print(f'{stock}->{buy_sell} -> 5min_BB:{open_bb5_perc} - D_BB:{open_bb1d_perc}  -  {price_pos} - {pre_candle}; {str_for_order}')
        #['Symbol', 'Buy / Sell', 'Open Price', 'Open 5m_BB %', 'Open 1D_BB %', 'PreDay-Close 1D-BB', 'Price Position', 'Pre Candle', 'Pre Candle Chng %']
        row_to_insert = [stock, buy_sell, open, open_bb5_perc, open_bb1d_perc, preday_close_BB, price_pos, pre_candle, round(preday_chng_perc,2), str_for_order]
        ws.range(f"A{i}:P{i}").value = row_to_insert
        '''
        rngused = ws.used_range
        #rngused.api.Sort
        rngused.api.Sort(Key1=ws.range("B2").api, Key2=ws.range("C2").api, Key3=ws.range("A2").api, Order1=2, Order2=2, Header=1, Orientation=1)
        '''
        i = i + 1
        if i % 150 == 0:
            print("\n", end="")

    ws.autofit()
    wb.save()

pre_market_open()
