import Stock_List
import pandas as pd
import yfinance as yf
import datetime as dt
import talib
import nsepython as nse
import Indication

'''
    print(data_nse_1d.keys())
    #print(data_nse_1d[['CH_TRADE_HIGH_PRICE', 'CH_TRADE_LOW_PRICE', 'CH_OPENING_PRICE', 'CH_CLOSING_PRICE']])
    print(data_nse_1d[['CH_SYMBOL','CH_TOTAL_TRADES', 'CH_TOT_TRADED_QTY']])
    # CH_TIMESTAMP -> 2025-09-17
    #mTIMESTAMP-> 17-Sep-2025
    #TIMESTAMP -> 2025-09-16T18:30:00.000Z
    exit()
'''


def BB_Low_Touch(data:list):
    bb_h, bb_m, bb_l = talib.BBANDS(data, timeperiod=21)

    for i in range (0, 12) :
        if (data[-1-i] <= bb_l[-1-i]) :
            break
    #return (bb_candle_low, bb_candle_high)
    return i+1

def get_chart(data:dict, stck):

    open_d = data['Open'][stck].values.tolist()
    high_d = data['High'][stck].values.tolist()
    low_d = data['Low'][stck].values.tolist()
    close_d = data['Close'][stck].values.tolist()
    volume_v = data['Volume'][stck].values.tolist()
    chart = {'open': open_d, 'high': high_d, 'low': low_d, 'close': close_d, 'volume': volume_v}
    #print(chart)
    chart_df = pd.DataFrame(chart)
    return chart_df

def find_Patern():
    currenttime = dt.datetime.now()
    print("Currenttime: ", currenttime)

    #data_1d = yf.download(Stock_List.yf_NIFTY_250, period='10d', interval='1d', rounding=True, ignore_tz=True)
    data_1d = yf.download("VBL.NS", period='2d', interval='15m', rounding=True, ignore_tz=True)
    print(data_1d.keys())
    print(data_1d.head(18))
    exit()
    stock_lst = data_1d['Open'].keys().to_list()
    data_1d.dropna(inplace=True)

    for stock in stock_lst:
        l_hist_data_df = get_chart(data_1d, stock)
        latest_close = l_hist_data_df['close'].iloc[-1]
        l_hist_data_df_numpy = l_hist_data_df['close'].to_numpy()
        ema_21 = talib.EMA(l_hist_data_df_numpy, timeperiod=21)
        if latest_close > ema_21[-1] :
            continue
        else:
            j = BB_Low_Touch(l_hist_data_df_numpy)
            if j >= 10 :
                continue
            print(stock, " - BB Touch Candle : ", j)
            bb_touch_low = l_hist_data_df['low'].iloc[-j]
            bb_touch_high = l_hist_data_df['high'].iloc[-j]
            RSI, RSI_chng, RSI_ma_cross = Indication.RSI_indicator((l_hist_data_df_numpy))
            ema_100 = talib.EMA(l_hist_data_df_numpy, timeperiod=100)
            RSI = round(RSI,2)
            j = 0

        print(f'{stock} ->  RSI:{RSI}   -BB Touch Low:{bb_touch_low}  - LTP:{latest_close}   -BB Touch High:{bb_touch_high}')

    del l_hist_data_df_numpy

    del l_hist_data_df
    #del l_hist_data_df_numpy

    print("Time Difference :", dt.datetime.now() - currenttime)


    del data_1d

find_Patern()
