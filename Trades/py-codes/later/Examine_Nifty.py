import time
import datetime
from datetime import timedelta
import talib as ta
import pandas as pd
#import xlwings
import dhanhq
from dhanhq import DhanContext
import Stock_List
from Stock_List import *
import warnings
import tkinter as tk


warnings.filterwarnings("ignore", category=FutureWarning)

'''
Examine whether NSE option is ready to buy or sell
1. Examine trend for 5min, 15min and 1H candle; use EMA 5p, 10p, 21p and 30p; if LTP just crossed up or down 30p EMA then buy/sell signal.
2. Check for 21 candles for highs and lows and figure out if higher high or lower low is forming.
3. If latest high is less than 1.61 of previous high-low then it could be a signal of reversal; it has lost its strength.
4. RSI of 14 period and RSI_MA of 14 and smoothing for 21 period; if RSI crossed up/down RSI_MA, buy/sell signal.
5. Volume; if volume is reducing gradually then the strength of the trend is also getting weaker.
6. Price will reverse from 1.61% of previous high-low range on 5min candle.
Symbol | LTP | Pre-High | Pre-Low | Price-Pos | Trend | EMA | RSI Vs MA | Volume Vs MA | Latest high/Low 1.61% | Low crossed pre-High | Current High-Low | Fib-.50, Fib-.618
'''

fno_dict = {
'NIFTY':'13',
'NIFTY 28 APR 23600 CALL':'72246', 'NIFTY 28 APR 23600 PUT':'72248', 'NIFTY 28 APR 23650 CALL':'72249', 'NIFTY 28 APR 23650 PUT':'72250',
'NIFTY 28 APR 23700 CALL':'72251', 'NIFTY 28 APR 23700 PUT':'72252', 'NIFTY 28 APR 23750 CALL':'72253', 'NIFTY 28 APR 23750 PUT':'72254',
'NIFTY 28 APR 23800 CALL':'72255', 'NIFTY 28 APR 23800 PUT':'72256', 'NIFTY 28 APR 23850 CALL':'72257', 'NIFTY 28 APR 23850 PUT':'72258',
'NIFTY 28 APR 23900 CALL':'72259', 'NIFTY 28 APR 23900 PUT':'72260', 'NIFTY 28 APR 23950 CALL':'72261', 'NIFTY 28 APR 23950 PUT':'72262',
'NIFTY 28 APR 24000 CALL':'72263', 'NIFTY 28 APR 24000 PUT':'72264', 'NIFTY 28 APR 24050 CALL':'72265', 'NIFTY 28 APR 24050 PUT':'72266',
'NIFTY 28 APR 24100 CALL':'72267', 'NIFTY 28 APR 24100 PUT':'72268', 'NIFTY 28 APR 24150 CALL':'72269', 'NIFTY 28 APR 24150 PUT':'72270',
'NIFTY 28 APR 24200 CALL':'72271', 'NIFTY 28 APR 24200 PUT':'72272', 'NIFTY 28 APR 24250 CALL':'72277', 'NIFTY 28 APR 24250 PUT':'72278',
'NIFTY 28 APR 24300 CALL':'72279', 'NIFTY 28 APR 24300 PUT':'72311', 'NIFTY 28 APR 24350 CALL':'72312', 'NIFTY 28 APR 24350 PUT':'72316',
'NIFTY 28 APR 24400 CALL':'72317', 'NIFTY 28 APR 24400 PUT':'72322', 'NIFTY 28 APR 24450 CALL':'72323', 'NIFTY 28 APR 24450 PUT':'72324',
'NIFTY 28 APR 24500 CALL':'72325', 'NIFTY 28 APR 24500 PUT':'72326', 'NIFTY 28 APR 24550 CALL':'72327', 'NIFTY 28 APR 24550 PUT':'72328',
'NIFTY 28 APR 24600 CALL':'72329', 'NIFTY 28 APR 24600 PUT':'72330', 'NIFTY 28 APR 24650 CALL':'72331', 'NIFTY 28 APR 24650 PUT':'72332',
'NIFTY 28 APR 24700 CALL':'72333', 'NIFTY 28 APR 24700 PUT':'72334'
}

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzY3NjY4NTc5LCJpYXQiOjE3Njc1ODIxNzksInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.9M9v7n-ues3r6SjwGTgc4u99qelAg49uWIV0osk5Opv8ePuu9vzfIRptDf-bueEa0axYVjJjc6hsK7jFkYOShQ'
token_id = Dhan_access.token_id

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
        print("Morning Trade # conn_object #", e)
# End of Initial Class

def data_from_dhan(symbol:str, interval:str):
    data_yf = {}
    sec_id = ""
    symbol_name = ""
    segment = ""
    inst = ""

    if symbol == "NIFTY": # in all_indexs_yf_dhan.keys():
        segment = "IDX_I"
        inst = "INDEX"
        #sec_id = fno_dict[symbol][-1]
        sec_id = '13'
    elif symbol.split(" ")[-1]=="CALL" or symbol.split(" ")[-1]=="PUT":    # symbol in NIFTY_500_Dhan.keys():
        segment = "NSE_FNO"   # "NSE_EQ"   #, ,
        inst = "OPTIDX"       # "EQUITY"
        #sec_id = fno_dict[symbol] #[-1]
        sec_id = Stock_List.fno_dict[symbol]
        #if symbol in NIFTY_500_Dhan.keys():
         #   sec_id = NIFTY_500_Dhan[symbol]
    else:
        print(f"No data found for {symbol}")
        return data_yf

    #print(f'Line 71 : Segment={segment}; Instrument={inst}; Sec_Id={sec_id}')
    while True:
        #data_dhan = Initial.con_obj.intraday_minute_data(sec_id, segment, inst, start_date, Initial.end_str, interval)
        if interval == '1d' :
            data_dhan = Initial.con_obj.historical_daily_data(sec_id, segment, inst, Initial.start_str, Initial.end_str)
            #print(f'{symbol}, {sec_id} -> {data_dhan['remarks']['error_type']}...')
        elif interval == '5m' :
            data_dhan = Initial.con_obj.intraday_minute_data(sec_id, segment, inst, Initial.predayfor5min, Initial.end_str, 5)
        elif interval == '15m' :
            data_dhan = Initial.con_obj.intraday_minute_data(sec_id, segment, inst, Initial.predayfor15min, Initial.end_str, 15)
        elif interval == '60m' :
            data_dhan = Initial.con_obj.intraday_minute_data(sec_id, segment, inst, Initial.predayfor60min, Initial.end_str, 60)
        else :
            data_dhan = data_yf
        # print(symbol,"->", data_dhan)
        #print(data_dhan['remarks'])
        #print("Line 86: Data_dhan", data_dhan)
        #exit()
        if data_dhan.get('status') == 'success':
            return data_dhan['data']
        elif (data_dhan['remarks']['error_type'] == 'Invalid_Authentication'):
            print(f'Pattern_Dhan # Dhan API link has expired - get new Token_id')
            exit()
        elif (data_dhan['remarks']['error_type'] == 'Input_Exception'):
            break
        else:
            #print(f'Pattern_Dhan # Retrying getting data for {symbol}, {sec_id} -> {data_dhan['remarks']['error_type']}...')
            print("!", end="")
            time.sleep(0.8)
    return data_yf
# End of data_from_dhan(symbol)

def expiry():
    holiday_list = ["2026-03-31", "2026-04-03", "2026-04-14", "2026-05-01", "2026-05-28", "2026-06-26", "2026-09-14",
                    "2026-10-02", "2026-10-20", "2026-11-10", "2026-11-24", "2026-12-25"]
    weekdaynum = Initial.today.weekday()
    expirydiff = 8-weekdaynum
    expiry_date = Initial.today + datetime.timedelta(days=expirydiff)
    #print(f'Line 118: Daynum:{weekdaynum}, expiry_date:{expiry_date}')
    #exit()
    if expiry_date.strftime("%Y-%m-%d") in holiday_list:      #  ("%Y-%m-%d")
        #print("date found in list")
        print("-", end="")
        #expiry_date = Initial.today + datetime.timedelta(days=(8 - weekdaynum))
        expiry_date = expiry_date - datetime.timedelta(days=1)

    expiry_str = expiry_date.strftime("%d %b").upper()
    return expiry_str

def ema_patha(closes:list):
    ema10p = ta.EMA(closes, timeperiod=10)
    ema21p = ta.EMA(closes, timeperiod=21)
    ema30p = ta.EMA(closes, timeperiod=30)
    ema_crs = ""
    ltp_crs = ""

    ema_crs = 'EMA 10P UP 21P' if ema10p[-1] > ema21p[-1] and ema10p[-2] < ema21p[-2] else ema_crs
    ema_crs = f'{ema_crs}; EMA 10P UP 30P' if ema10p[-1] > ema30p[-1] and ema10p[-2] < ema30p[-2] else ema_crs
    ema_crs = f'{ema_crs}; EMA 21P UP 30P' if ema21p[-1] > ema30p[-1] and ema21p[-2] < ema30p[-2] else ema_crs
    ema_crs = f'{ema_crs}; ema 10p down 21p' if ema10p[-1] < ema21p[-1] and ema10p[-2] > ema21p[-2] else ema_crs
    ema_crs = f'{ema_crs}; ema 10p down 30p' if ema10p[-1] < ema30p[-1] and ema10p[-2] < ema30p[-2] else ema_crs
    ema_crs = f'{ema_crs}; ema 21p down 30p' if ema21p[-1] < ema30p[-1] and ema21p[-2] < ema30p[-2] else ema_crs

    ltp_crs = f'LTP UP 10P' if closes[-1] > ema10p[-1] and closes[-2] < ema10p[-2] else ltp_crs
    ltp_crs = f'LTP UP 21P' if closes[-1] > ema21p[-1] and closes[-2] < ema21p[-2] else ltp_crs
    ltp_crs = f'LTP UP 30P' if closes[-1] > ema30p[-1] and closes[-2] < ema30p[-2] else ltp_crs
    ltp_crs = f'ltp down 10p' if closes[-1] < ema10p[-1] and closes[-2] > ema10p[-2] else ltp_crs
    ltp_crs = f'ltp down 21p' if closes[-1] < ema21p[-1] and closes[-2] > ema21p[-2] else ltp_crs
    ltp_crs = f'ltp down 30p' if closes[-1] < ema30p[-1] and closes[-2] > ema30p[-2] else ltp_crs

    return ema_crs, ltp_crs
# End of emi_patha(closes:list)

def rsi_de(closes:list):
    rsi = ta.RSI(closes, timeperiod=14)
    rsi_ma = ta.EMA(rsi, timeperiod=21)
    for i in range(1,4):
        if (rsi[-i] > rsi_ma[-i]) and (rsi[i-1] < rsi_ma[i-1]):
            rsi_crs = f'RSI UP MA'
            break
        elif(rsi[-i] < rsi_ma[-i]) and (rsi[i - 1] > rsi_ma[i - 1]):
            rsi_crs = f'rsi down MA'
            break
        else:
            rsi_crs="-"

    return str(round(rsi[-1],2)), rsi_crs
# End of rsi_de(closes:list):

def highs_lows(whole_data:dict):
    lows, highs = [], []
    for i in range(3, 40):
        if (whole_data['low'][i-2] < whole_data['low'][i-3]) and (whole_data['high'][i-2] > whole_data['high'][i-3]) :
            continue
        if (whole_data['low'][i-2] < whole_data['low'][i-1]) and (whole_data['low'][i-2] < whole_data['low'][i-3]) :
            lows = lows + [whole_data['low'][i-2]]
        if (whole_data['high'][i-2] > whole_data['high'][i-1]) and (whole_data['high'][i-2] > whole_data['high'][i-3]) :
            highs = highs + [whole_data['high'][i-2]]

    for j in range(1, 3):
        trend_lows = ""
        trend_highs = ""
        if lows[-j] > lows[-j-1] and lows[-j-1] > lows[-j-2]:
            trend_lows = f'HIGHER LOWS'
        elif lows[-j] < lows[-j-1] and lows[-j-1] < lows[-j-2]:
            trend_lows = f'lower lows'
        else:
            trend_lows = "-"

        if highs[-j] > highs[-j-1] and highs[-j-1] > highs[-j-2]:
            trend_highs = f'HIGHER HIGHS'
        elif highs[-j] < highs[-j-1] and highs[-j-1] < highs[-j-2]:
            trend_highs = f'lower highs'
        else:
            trend_highs = "-"

        #fib_range = abs(highs[-1] - lows[-1])

        return lows[-1], highs[-1], trend_lows, trend_highs
# End of highs_lows(whole_data:dict):

def html_bana(table_data:pd.DataFrame):
    pass
# End of def html_bana(table_data:pd.DataFrame)

def get_option_chain():
    option_chain = Initial.con_obj.option_chain (13, "IDX_I", "2026-03-02")
    #{     "UnderlyingScrip":13, "UnderlyingSeg":"IDX_I", "Expiry":"2024-10-31" }
    opt_chain_dict = {}
    if option_chain['status'] != 'success':
        print("Line 218 : No Option Chain data")
        exit()
    nse_ltp = option_chain['data']['data']['last_price']
    r = nse_ltp % 50
    atm = round(nse_ltp - r)
    #print(nse_ltp, atm)
    #print(option_chain['data']['data']['oc'].keys())  # all Strikes
    #print(option_chain['data']['data']['oc'])
    #atm_strike = f'{atm}.000000'
    #print(option_chain['data']['data']['oc'][atm_strike])
    # {'ce': {'average_price': 169.13, 'greeks': {'delta': 0.57897, 'theta': -13.43067, 'gamma': 0.00113, 'vega': 14.15432}, 'implied_volatility': 9.601239731313283,
    # 'last_price': 174.4, 'oi': 4467905, 'previous_close_price': 186.8, 'previous_oi': 2952755, 'previous_volume': 13269360, 'security_id': 64860, 'top_ask_price': 174.4,
    # 'top_ask_quantity': 845, 'top_bid_price': 171.8, 'top_bid_quantity': 195, 'volume': 44609175},
    # 'pe': {'average_price': 152.14, 'greeks': {'delta': -0.43346, 'theta': -8.33393, 'gamma': 0.00094, 'vega': 14.23684}, 'implied_volatility': 11.602877160412842,
    # 'last_price': 136, 'oi': 4835805, 'previous_close_price': 167.85, 'previous_oi': 2693145, 'previous_volume': 6637410, 'security_id': 64861, 'top_ask_price': 136.5,
    # 'top_ask_quantity': 130, 'top_bid_price': 134.05, 'top_bid_quantity': 65, 'volume': 38112750}}

    for i in range(0,16):
        for j in (-1, 1):
            strike = f'{atm+i*j*50}' #.000000'
            for c_p in ('ce', 'pe') :
                #strike_m = f'{atm-i*50}' #.000000'
                opt_str = f'NIFTY {expiry()} {strike} CALL' if c_p == 'ce' else "-"
                opt_str = f'NIFTY {expiry()} {strike} PUT' if c_p == 'pe' else opt_str
                #print(f'Line 237:{opt_str}; {c_p}')
                secid = option_chain['data']['data']['oc'][f'{strike}.000000'][c_p]['security_id']
                oi = option_chain['data']['data']['oc'][f'{strike}.000000'][c_p]['oi']
                vol = option_chain['data']['data']['oc'][f'{strike}.000000'][c_p]['volume']
                delta = option_chain['data']['data']['oc'][f'{strike}.000000'][c_p]['greeks']['delta']
                theta = option_chain['data']['data']['oc'][f'{strike}.000000'][c_p]['greeks']['theta']
                gamma = option_chain['data']['data']['oc'][f'{strike}.000000'][c_p]['greeks']['gamma']
                vega = option_chain['data']['data']['oc'][f'{strike}.000000'][c_p]['greeks']['vega']
                top_ask_price = option_chain['data']['data']['oc'][f'{strike}.000000'][c_p]['top_ask_price']
                top_ask_qty = option_chain['data']['data']['oc'][f'{strike}.000000'][c_p]['top_ask_quantity']
                top_bid_price = option_chain['data']['data']['oc'][f'{strike}.000000'][c_p]['top_bid_price']
                top_bid_quantity = option_chain['data']['data']['oc'][f'{strike}.000000'][c_p]['top_bid_quantity']
                volatility = option_chain['data']['data']['oc'][f'{strike}.000000'][c_p]['implied_volatility']

                opt_chain_dict.update({f'{opt_str}':{'sec_id':secid, 'oi':oi, 'volume':vol, 'delta':delta, 'theta':theta, 'gamma':gamma, 'vega':vega,
                                                     'top_ask_price':top_ask_price, 'top_ask_qty': top_ask_qty, 'top_bid_price':top_bid_price,
                                                     'top_bid_quantity':top_bid_quantity, 'volatility':volatility}})
    #print(opt_chain_dict.keys())
    #print(opt_chain_dict)
    return opt_chain_dict

#get_option_chain()

def print_indicators(item:str, min_candle:list):
    low_intr = ""
    high_intrv, trend_l_intrv, trend_h_intrv = "", "", ""
    ema_crs_intr, ltp_ema_crs_intr = "", ""
    rsi_intr, rsi_crs_intr = "", ""
    fib_50_intr, fib_l_161_intr, fib_h_161_intr = "", "", ""

    for interval in min_candle:
        #print(item, interval)
        data = data_from_dhan(item, interval)
        #print(data.keys())
        #exit()
        #data_5m = data_from_dhan(item, '5m')
        #data_15m = data_from_dhan(item, '15m')
        #if data_5m == {} or data_15m == {}:
        if data == {}:
            print(f"No data found for {item}{interval}")
            continue
        closes = pd.Series(data['close']).to_numpy()
        highs = pd.Series(data['high']).to_numpy()
        lows = pd.Series(data['low']).to_numpy()
        #closes_5 = pd.Series(data_5m['close']).to_numpy()
        #closes_15 = pd.Series(data_15m['close']).to_numpy()

        low, high, trend_l, trend_h = highs_lows(data)
        low_intr = f"{low_intr}; {low}"
        high_intrv = f"{high_intrv}; {high}"
        trend_l_intrv = f"{trend_l_intrv}; {trend_l}"
        trend_h_intrv = f"{trend_h_intrv}; {trend_h}"
        #low5, high5, trend_l_5, trend_h_5 = highs_lows(data_5m)
        #low15, high15, trend_l_15, trend_h_15 = highs_lows(data_15m)
        ema_crs, ltp_ema_crs = ema_patha(closes)
        ema_crs_intr = f"{ema_crs_intr}; {ema_crs}"
        ltp_ema_crs_intr = f"{ltp_ema_crs_intr}; {ltp_ema_crs}"
        #ema5_crs, ltp_ema5_crs = ema_patha(closes_5)
        #ema15_crs, ltp_ema15_crs = ema_patha(closes_15)
        rsi, rsi_crs = rsi_de(closes)
        rsi_intr = f"{rsi_intr}; {rsi}"
        rsi_crs_intr = f"{rsi_crs_intr}; {rsi_crs}"
        #rsi_5, rsi_5_crs = rsi_de(closes_5)
        #rsi_15, rsi_15_crs = rsi_de(closes_15)
        fib_range = high - low
        #fib5_range = high5 - low5
        #fib15_range = high15 - low15
        fib_50, fib_l_161, fib_h_161 = ((high + low) / 2), (high - fib_range * 1.61), (low - fib_range * 1.61)
        fib_50_intr = f"{fib_50_intr}; {fib_50}"
        fib_l_161_intr = f"{fib_l_161_intr}; {fib_l_161}"
        fib_h_161_intr = f"{fib_h_161_intr}; {fib_h_161}"
        #fib5_50, fib5_l_161, fib5_h_161 = ((high5 + low5) / 2), (high5 - fib5_range * 1.61), (low5 - fib5_range * 1.61)
        #fib15_50, fib15_l_161, fib15_h_161 = ((high15 + low15) / 2), (high15 - fib5_range * 1.61), (low15 - fib15_range * 1.61)
        atr = ta.ATR(highs, lows, closes, timeperiod=14)
        l_atr=round(atr[-1],2)

    print(f'{item}->{trend_h_intrv}, {trend_l_intrv}, {ltp_ema_crs_intr}, {ema_crs_intr}, RSI:{rsi_intr}, {rsi_crs_intr}, {l_atr}')


# End of print_indicators(all_inst:list)


def prodhan_func():
    currenttime = datetime.datetime.today()
    time915 = currenttime.replace(hour=9, minute=15, second=0, microsecond=0)
    nse_5m = data_from_dhan('NIFTY', '5m')   # '^NSEI':['NIFTY','13']
    #nse_1d = data_from_dhan('NIFTY', '1d')

    nse_ltp = nse_5m['close'][-1]
    #nse_ltp = nse_1d['close'][-1]
    print('Line 331 : NSE LTP=', nse_ltp)
    remainder = nse_ltp % 100
    call_strike = round(nse_ltp / 100) * 100
    put_strike = call_strike + 100
    print('Line 335 : call strike=', call_strike)
    all_inst = ['NIFTY']
    #all_inst = []
    l_call_opt = []
    l_put_opt = []

    for i in range(0,7):
        l_call_opt = l_call_opt + [f'NIFTY {expiry()} {call_strike + i*100} CALL']
        l_call_opt = l_call_opt + [f'NIFTY {expiry()} {call_strike - i * 100} CALL'] if i != 0 else l_call_opt
        l_put_opt = l_put_opt + [f'NIFTY {expiry()} {put_strike + i * 100} PUT']
        l_put_opt = l_put_opt + [f'NIFTY {expiry()} {put_strike - i * 100} PUT'] if i != 0 else l_put_opt

        #all_inst = all_inst + [f'NIFTY {expiry()} {call_strike + i*100} CALL']
        #all_inst = all_inst + [f'NIFTY {expiry()} {put_strike + i*100} PUT']
        #all_inst = all_inst + [f'NIFTY {expiry()} {call_strike - i*100} CALL']
        #all_inst = all_inst + [f'NIFTY {expiry()} {put_strike - i*100} PUT']
    sort_call = l_call_opt[1:-1]
    sort_call.sort()
    sort_put = l_put_opt[1:-1]
    sort_put.sort()
    call_opt = [l_call_opt[0]] + sort_call
    put_opt = [l_put_opt[0]] + sort_put
    print(call_opt)
    print(put_opt)

    root = tk.Tk()
    root.title("Examine Nifty")
    root.geometry("300x150")
    label = tk.Label(root, text=f"Examine Nifty : {call_opt[0]}; \n\n{put_opt[0]}")
    label.pack(pady=30)
    button = tk.Button(root, text="Close", command=root.destroy)
    button.pack()
    root.mainloop()

    final_dict = {}
    indicators = []

    print("------- Now the CALL ---------")
    for item in call_opt:
        #print_indicators(item, ['60m', '15m', '5m'])
        pass
    print("------- Now the PUT ----------")
    for item in put_opt:
        #print_indicators(item, ['60m', '15m', '5m'])
        pass
    print("-----------------")
    print_indicators('NIFTY', ['1d', '60m', '15m', '5m'])
    print_indicators(call_opt[0], ['60m', '15m', '5m'])
    print_indicators(put_opt[0], ['60m', '15m', '5m'])
    greeks = get_option_chain()
    call_delta, call_theta, call_gamma, call_oi = greeks[call_opt[0]]['delta'], greeks[call_opt[0]]['theta'], \
    greeks[call_opt[0]]['gamma'], greeks[call_opt[0]]['oi']
    put_delta, put_theta, put_gamma, put_oi = greeks[put_opt[0]]['delta'], greeks[put_opt[0]]['theta'], \
    greeks[put_opt[0]]['gamma'], greeks[put_opt[0]]['oi']
    print(f'{call_opt[0]}->Delta:{call_delta}, Theta:{call_theta}, Gamma:{call_gamma}, OI:{call_oi}')
    print(f'{put_opt[0]}->Delta:{put_delta}, Theta:{put_theta}, Gamma:{put_gamma}, OI:{put_oi}')

    for pos in range(0,6):   # C
        print("=========================================")
        c_pos = pos
        #p_pos = 7-minus if pos != 0 else 0
        p_pos = 0-pos
        call_delta, call_theta, call_gamma, call_oi = greeks[call_opt[pos]]['delta'], greeks[call_opt[pos]]['theta'], greeks[call_opt[pos]]['gamma'], greeks[call_opt[pos]]['oi']
        put_delta, put_theta, put_gamma, put_oi = greeks[put_opt[p_pos]]['delta'], greeks[put_opt[p_pos]]['theta'], greeks[put_opt[p_pos]]['gamma'], greeks[put_opt[p_pos]]['oi']
        print(f'{call_opt[pos]}->Delta:{call_delta}, Theta:{call_theta}, Gamma:{call_gamma}, OI:{call_oi}')
        print(f'{put_opt[p_pos]}->Delta:{put_delta}, Theta:{put_theta}, Gamma:{put_gamma}, OI:{put_oi}')

    call_deltas={}
    put_deltas={}
    for i in range(0,7) :
        call_delta = greeks[call_opt[i]]['delta']
        put_delta = greeks[put_opt[i]]['delta']
        call_deltas.update({call_opt[i].split()[-2]:call_delta})
        put_deltas.update({put_opt[i].split()[-2]:put_delta})

    print("CALL Deltas->", call_deltas)
    print("PUT Deltas->", put_deltas)

    '''
    indicators = []  # Symbol : LTP | Pre-High | Pre-Low | Price-Pos | Trend | EMA | RSI | RSI Vs MA | Volume Vs MA | Latest high/Low 1.61% | Low crossed pre-High | Current High-Low | Fib-.50, Fib-.618

    nse_1d = data_from_dhan('NIFTY', '1d')
    if currenttime.weekday() > 4 and currenttime > time915:
        nse_1d_closes = pd.Series(nse_1d['close'] + [nse_ltp]).to_numpy()
    else:
        nse_1d_closes = pd.Series(nse_1d['close'])
    nse_indicators = []
    '''



prodhan_func()