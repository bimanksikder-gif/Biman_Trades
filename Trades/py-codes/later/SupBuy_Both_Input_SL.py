#import Biman_Dhan_API_Calls as API_calls
import datetime
from datetime import timedelta
import time
#from plyer import orientation
import Stock_List
import sys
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

class Tues_day :
    currenttime = datetime.datetime.now()
    yes_date = (currenttime - timedelta(days=4)).strftime("%Y-%m-%d")
    to_date = currenttime.strftime("%Y-%m-%d")

    Tues_holiday = ["2026-03-31", "2026-04-03", "2026-04-14", "2026-05-01", "2026-05-28", "2026-06-26", "2026-09-14",
                    "2026-10-02", "2026-10-20", "2026-11-10", "2026-11-24", "2026-12-25"]

    weekdaynum = currenttime.weekday()
    expirydiff = 8 - weekdaynum
    expiry_date = currenttime + datetime.timedelta(days=expirydiff)
    if expiry_date.strftime("%Y-%m-%d") in Tues_holiday:  # ("%Y-%m-%d")
        print("date found in list")
        expiry_date = expiry_date - datetime.timedelta(days=1)

    # thistuesday = currenttime + timedelta(days=(expirydiff))  # calculate next Thursday
    # nexttuesday = thistuesday + timedelta(days=7)
    # thistues_str = thistuesday.strftime("%Y-%m-%d")
    #
    # if thistues_str in Tues_holiday:
    #     nexttuesday = nexttuesday - timedelta(days=1)
    #     thistuesday = thistuesday - timedelta(days=1)

    expiry_str = expiry_date.strftime("%d %b").upper()

    # NIFTY 13 FEB 23900 PUT
    def opt_string(strikeprice:float):
        call_strike = 0
        put_strike = 0
        strike = round((float(strikeprice) / 50), 0) * 50
        strike = int(strike)

        if Tues_day.weekdaynum == 2 :
            #expiry = Tues_day.nexttuesday.strftime("%d %b").upper()
            opt_str = f'NIFTY {Tues_day.expiry_str} {int(strike)}'
        else:
            #expiry = Tues_day.thistuesday.strftime("%d %b").upper()
            opt_str = f'NIFTY {Tues_day.expiry_str} {int(strike)}'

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
        'transactionType' : 'BUY',    # "SELL"
        "exchangeSegment": "NSE_FNO",   # "NSE_EQ"
        "productType": "CNC", #"INTRADAY", "MARGIN", "MTF"
        "orderType": "MARKET",  # "LIMIT"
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
        data = Initial.conn_object().intraday_minute_data(secid, "NSE_FNO", "OPTIDX", Tues_day.yes_date, Tues_day.to_date, interval)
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
    if len(sys.argv) < 1 :
        print(f'Line 164 : No command line argument')
    elif len(sys.argv) == 3 :
        call_strk = (float(sys.argv[1]) // 50)*50
        put_strk = (float(sys.argv[2]) // 50)*50

        if float(sys.argv[1]) > float(sys.argv[1]):
            call_strk = (float(sys.argv[2]) // 50)*50
            put_strk = (float(sys.argv[1]) // 50)*50
    else:
        nse_5_whole = Initial.conn_object().intraday_minute_data('13', "IDX_I", "INDEX", Tues_day.yes_date,
                                                                 Tues_day.to_date, 5)
        nse_5 = nse_5_whole['data']
        ltp_nse = nse_5['close'][-1]
        call_strk = ltp_nse - 50
        put_strk = ltp_nse + 50

    call_str = Tues_day.opt_string(call_strk) + " CALL"
    put_str = Tues_day.opt_string(put_strk) + " PUT"

    call_1 = get_intraday_data(call_str, 1)
    put_1 = get_intraday_data(put_str, 1)

    call1_atr = get_atr(call_1)
    put1_atr = get_atr(put_1)

    call_prc = call_1['close'][-1]
    call_SL = min(call_1['open'][-1], call_1['close'][-1])
    call_SL = round(call_SL, 2)
    call_target = round((round((call_prc + call1_atr*2.5)/0.05)*0.05),2)  #float(call5_bb_h)

    put_prc = put_1['close'][-1]
    put_SL = min(put_1['open'][-1], put_1['close'][-1])
    put_SL = round(put_SL, 2)
    put_target = round((round((put_prc + put1_atr*2.5)/0.05) * 0.05),2) #float(put5_bb_h)

    print(call_str, ":", " Call Lot:", 65, " Price:", call_prc, "Call Target:", call_target, "Call SL", call_SL)
    print(put_str, ":", " Put Lot:", 65, " Price:", put_prc, "Put Target", put_target, "Put SL", put_SL)

    endtime = datetime.datetime.now()
    print((endtime - starttime).total_seconds())
    exit()
    input_sl = input(f'Call SL={call_SL}; Put SL={put_SL}  : provide new SL with space: ')
    call_SL = float(input_sl.split(" ")[0]) if input_sl.split(" ")[0] != 0 else call_SL
    put_SL = float(input_sl.split(" ")[1]) if input_sl.split(" ")[1] != 0 else put_SL

    call_id = Initial.watchlist[call_str]
    put_id = Initial.watchlist[put_str]

    print(f'{call_str} -> SL:{call_SL} -> Target:{call_target}')
    print(f'{put_str} -> SL:{put_SL} -> Target:{put_target}')

    exit()

    # call_ord_id, call_ord_status = place_super_order(call_sec_id, call_lot, call_target, call_SL)
    REST_super_order(call_id, 65, call_target, call_SL)
    # put_ord_id, put_ord_status = place_super_order(put_sec_id, put_lot, put_target, put_SL)
    REST_super_order(put_id, 65, put_target, put_SL)
    # print("FNO SuperBuy Both #", call_ord_id, put_ord_id)
    exit()


fno_buy_both() # 25100 25500; call_strike put_strike