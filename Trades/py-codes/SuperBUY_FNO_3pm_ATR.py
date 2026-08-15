#import Biman_Dhan_API_Calls as API_calls
import datetime
from datetime import timedelta
import time
#from plyer import orientation
import Stock_List
#import sys
import requests
import pandas as pd
import talib as ta
#import Indication
import dhanhq
from dhanhq import DhanContext
#from dhanhq import marketfeed
#import threading

#import subprocess
#subprocess.run(["python","instrument_file_write.py"])   # get list of OPTION-SEC_ID
#exit()

# buy FNO for both sides with SL, one will take loss and other will ride the up-trend
# py FNO_SuperBuy_Both NSElevel(25000) put/call/PUT/CALL/p/c/P/C LOT

class Initial :
    client_code = "1101185795"
    #token_id = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzU4OTQ1OTUwLCJ0b2tlbkNvbnN1bWVyVHlwZSI6IlNFTEYiLCJ3ZWJob29rVXJsIjoiIiwiZGhhbkNsaWVudElkIjoiMTEwMTE4NTc5NSJ9.po_lJPbRDKESQ7RB_1zAJjhjdeoPPHAvBFC46yKi9Jjo-Np7sGrtwYSGRHDDFay68W6jYqzKaTT6NKItE4-GUg"
    token_id = Stock_List.Dhan_access.token_id

    def conn_object(argument="noneed"):
        try:
            # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
            dhan_context = DhanContext(Initial.client_code, Initial.token_id)
            connection_object = dhanhq.dhanhq(dhan_context)
            return connection_object
        except Exception as e:
            print("FNO SuperBuy # conn_object #", e)

    lot_size = 65

    watchlist = { 'NIFTY':'13',

}

class Tues_day :
    currenttime = datetime.datetime.now()
    time1500 = currenttime.replace(hour=15, minute=00, second=0, microsecond=0)
    time145950 = currenttime.replace(hour=14, minute=59, second=50, microsecond=0)
    time145900 = currenttime.replace(hour=14, minute=59, second=00, microsecond=0)
    #yes_date = (currenttime - timedelta(days=4)).strftime("%Y-%m-%d")
    to_date = currenttime.strftime("%Y-%m-%d")

    Tues_holiday = ["2026-03-31", "2026-04-03", "2026-04-14", "2026-05-01", "2026-05-28", "2026-06-26", "2026-09-14",
                    "2026-10-02", "2026-10-20", "2026-11-10", "2026-11-24", "2026-12-25"]

    weekdaynum = currenttime.weekday()

    daydiff = (1 - weekdaynum) % 7
    daydiff = daydiff or 7

    thistuesday = currenttime + timedelta(days=(daydiff))  # calculate next Thursday
    nexttuesday = thistuesday + timedelta(days=7)
    thistues_str = thistuesday.strftime("%Y-%m-%d")

    if thistues_str in Tues_holiday:
        nexttuesday = nexttuesday - timedelta(days=1)
        thistuesday = thistuesday - timedelta(days=1)

    # NIFTY 13 FEB 23900 PUT
    def opt_string(strikeprice:float):
        call_strike = 0
        put_strike = 0
        strike = round((float(strikeprice) / 50), 0) * 50
        strike = int(strike)

        if Tues_day.weekdaynum < 2 :
            expiry = Tues_day.nexttuesday.strftime("%d %b").upper()
            opt_str = f'NIFTY {expiry} {int(strike)}'
        else:
            expiry = Tues_day.thistuesday.strftime("%d %b").upper()
            opt_str = f'NIFTY {expiry} {int(strike)}'

        return (opt_str)

#print(Thurs_day.this_Thurs())
#print(Thurs_day.next_Thurs())

def REST_super_order(sec_id:str, qty:int, target:float, SL:float) :

    #curl --request POST \
    url = "https://api.dhan.co/v2/super/orders"
    headers = {
        'Content-Type': 'application/json',
        'access-token': Initial.token_id,
        'client-id' : Initial.client_code
    }
    payload = {
        'dhanClientId' : Initial.client_code,
        'transactionType' : 'BUY',
        "exchangeSegment": "NSE_FNO",
        "productType": "INTRADAY",  #"CNC",
        "orderType": "MARKET",
        "securityId": sec_id,
        "quantity": qty,
        "price": 0,
        "targetPrice": target,
        "stopLossPrice": SL,
        "trailingJump": 0.05
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code ==200:
        print("FNO SuperBuy Both # Order placed : ", response.json())
    else:
        print("FNO SuperBuy Both # failed order : ", response.status_code, " $-$ ", response.text)
#REST_super_order(sec_id:str, qty:int, target:float, SL:float) :

def get_intraday_data(symbol:str, interval:int):
    data = {}
    #secid = Initial.watchlist[symbol]
    secid = Stock_List.fno_dict[symbol]
    while True:
        data = Initial.conn_object().intraday_minute_data(secid, "NSE_FNO", "OPTIDX", Tues_day.to_date, Tues_day.to_date, interval)
        if data.get('status') == 'success':
            break
        elif (data['remarks']['error_type'] == 'Invalid_Authentication'):
            print(f'Pattern_Dhan # Dhan API link has expired - get new Token_id')
            exit()
        elif (data['remarks']['error_type'] == 'Input_Exception'):
            print("Sec_id not found for ", symbol)
        else:
            print(f'Pattern_Dhan # Retrying getting data for {symbol}, {secid} -> {data['remarks']['error_type']}...')
            time.sleep(0.8)
    return data['data']
# End of get_intraday_data(symbol:str)

def get_atr(data:dict):
    closes = pd.Series(data['close']).to_numpy()
    highs = pd.Series(data['high']).to_numpy()
    lows = pd.Series(data['low']).to_numpy()
    atr = ta.ATR(highs, lows, closes, timeperiod=14)
    l_atr = round(atr[-1], 2)

    return l_atr
# End of get_atr()

def fno_buy_both():  # strike_price call/put strike_diff lot_size
    starttime = datetime.datetime.now()
    if starttime < Tues_day.time145950 :
        print("Wait till 14:59. This takes 2 seconds to execute. Exiting...")
        exit()

    nse_5_whole = Initial.conn_object().intraday_minute_data('13', "IDX_I", "INDEX", Tues_day.to_date,
                                                             Tues_day.to_date, 15)
    nse_5 = nse_5_whole['data']
    ltp_nse = nse_5['close'][-1]
    call_strk = ltp_nse - 50
    put_strk = ltp_nse + 50
    call_str = Tues_day.opt_string(call_strk) + " CALL"
    put_str = Tues_day.opt_string(put_strk) + " PUT"

    while datetime.datetime.now() < Tues_day.time1500 :
        #ekhontime = datetime.datetime.now()
        print(".", end="")
        time.sleep(0.2)

    call_1 = get_intraday_data(call_str, 1)
    put_1 = get_intraday_data(put_str, 1)

    call1_atr = get_atr(call_1)
    put1_atr = get_atr(put_1)

    call_prc = call_1['close'][-1]
    #call_SL = max(call_1['low'][-2], call_1['low'][-1] * 0.987)
    call_color = min(call_1['open'][-1], call_1['close'][-1])
    call_body = abs(call_1['open'][-1] - call_1['close'][-1])
    call_l_wick = call_color - call_1['low'][-1]
    #call_SL = round(call_SL, 2)
    call_SL = call_1['low'][-1] if call_l_wick < call_body else call_color
    # call_target = call_chart1min_df['close'].iloc[-1] * 1.5
    #call_target = round((round((call_prc + call5_atr)/0.05)*0.05),2)  #float(call5_bb_h)
    call_target = round((round((call_prc + call1_atr*2.5)/0.05) * 0.05),2)  #float(call5_bb_h)
    #call_rrr = f'{round(call_prc - call_SL)} / {round(call_target - call_prc)}'
    put_prc = put_1['close'][-1]
    #put_SL = max(put_1['low'][-2], put_1['low'][-1] * 0.987)
    put_color = min(put_1['open'][-1], put_1['close'][-1])
    put_body = abs(put_1['open'][-1] - put_1['close'][-1])
    put_l_wick = put_color - put_1['low'][-1]
    put_SL = put_1['low'][-1] if put_l_wick < put_body else put_color
    #put_target = put_chart1min_df['close'].iloc[-1] * 1.5
    #put_target = round((round((put_prc + put5_atr)/0.05) * 0.05),2) #float(put5_bb_h)
    put_target = round((round((put_prc + put1_atr*2.5)/0.05) * 0.05),2) #float(put5_bb_h)
    #put_rrr = f'{round(put_prc - put_SL)} / {round(put_target - put_prc)}'

    print(call_str, ":", " Call Lot:", 65, " Price:", call_prc, "Call Target:", call_target, "Call SL", call_SL)
    print(put_str, ":", " Put Lot:", 65, " Price:", put_prc, "Put Target", put_target, "Put SL", put_SL)

    print(f'\t====NIFTY 50 ==== | ===={call_str}==== | ====={put_str}========')
    #print(f'RRR \t\t : Call RRR {call_rrr} **** | Put RRR {put_rrr}')

    call_id = Initial.watchlist[call_str]
    put_id = Initial.watchlist[put_str]
    # securities_list = {
    #     "NSE_FNO" : [int(call_id), int(put_id)]
    #     #"NSE_EQ": [1333, 2885]  # HDFC Bank, Reliance Industries
    #     #"BSE_EQ": [500010]  # Example: XYZ on BSE
    # }
    #
    # #data = Initial.conn_object().
    # try:
    #     # Use the ohlc_data method
    #     market_data = Initial.conn_object().ohlc_data(securities=securities_list)
    #     if market_data and market_data.get('status') == 'success':
    #         for exchange_segment, instruments in market_data['data'].items():
    #             for security_id, data in instruments.items():
    #                 print(f"Instrument: {security_id} ({exchange_segment})")
    #                 print(f"  Last Price: {data.get('last_price')}")
    #                 print(f"  Open: {data['ohlc'].get('open')}")
    #                 print(f"  High: {data['ohlc'].get('high')}")
    #                 print(f"  Low: {data['ohlc'].get('low')}")
    #                 print(f"  Close: {data['ohlc'].get('close')}")
    #     else:
    #         print("Failed to retrieve market data or status is not 'success'.")
    #         print("Response:", market_data)
    # except Exception as e:
    #     print(f"An error occurred: {e}")

    ekhonsomoy = datetime.datetime.now()

    kotosomoy = (ekhonsomoy - starttime).total_seconds()
    print('---------------Execution time ------------------------------: ', kotosomoy)
    exit()
    somoy_145957 = ekhonsomoy.replace(hour=14, minute=59, second=57, microsecond=0)
    somoy_1455 = ekhonsomoy.replace(hour=14, minute=55, second=00, microsecond=0)
    somoy_1530 = ekhonsomoy.replace(hour=15, minute=30, second=00, microsecond=0)

    print(f'{call_str} -> SL:{call_SL} -> Target:{call_target}')
    print(f'{put_str} -> SL:{put_SL} -> Target:{put_target}')

    while True :
        eisomoy = datetime.datetime.now()
        if eisomoy > somoy_1530 or eisomoy < somoy_1455:
            print("Not a good time")
            exit()
        elif eisomoy < somoy_1530 and eisomoy > somoy_145957:
            # call_ord_id, call_ord_status = place_super_order(call_sec_id, call_lot, call_target, call_SL)
            REST_super_order(call_id, 65, call_target, call_SL)
            # put_ord_id, put_ord_status = place_super_order(put_sec_id, put_lot, put_target, put_SL)
            REST_super_order(put_id, 65, put_target, put_SL)
            # print("FNO SuperBuy Both #", call_ord_id, put_ord_id)
            exit()
        else :
            timediff = (eisomoy - somoy_145957).total_seconds() - 1
            slp_sec = 60 if timediff > 65 else timediff/2 if timediff<30 and timediff>1 else 0.1 if timediff<=1 else 0.5
            slp_sec = round(slp_sec, 2)
            print(".", end="")
            time.sleep(slp_sec)


fno_buy_both() # 25100 c 200 6; strikePrice, put/call, strikeDiff, lotSize