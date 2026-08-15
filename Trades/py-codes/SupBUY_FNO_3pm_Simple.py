import datetime
import time
import Stock_List
import requests
import pandas as pd
import talib as ta
import dhanhq
from dhanhq import DhanContext

#import subprocess
#subprocess.run(["python","instrument_file_write.py"])   # get list of OPTION-SEC_ID
#exit()

# buy FNO for both sides with SL, one will take loss and other will ride the up-trend
# py FNO_SuperBuy_Both NSElevel(25000) put/call/PUT/CALL/p/c/P/C LOT


CALL_STRIKE = 24000
CALL_ATR = 0
PUT_STRIKE = 24300
PUT_ATR = 0
EXPIRY_CUR = "07 JUL"
EXPIRY_NEXT = "14 JUL"

FNO_DICT = {
    'NIFTY 07 JUL 23400 CALL':'44584', 'NIFTY 07 JUL 23400 PUT':'44585', 'NIFTY 07 JUL 23450 CALL':'44586', 'NIFTY 07 JUL 23450 PUT':'44587', 
'NIFTY 07 JUL 23500 CALL':'44588', 'NIFTY 07 JUL 23500 PUT':'44589', 'NIFTY 07 JUL 23550 CALL':'44590', 'NIFTY 07 JUL 23550 PUT':'44591', 
'NIFTY 07 JUL 23600 CALL':'44592', 'NIFTY 07 JUL 23600 PUT':'44593', 'NIFTY 07 JUL 23650 CALL':'44594', 'NIFTY 07 JUL 23650 PUT':'44595', 
'NIFTY 07 JUL 23700 CALL':'44605', 'NIFTY 07 JUL 23700 PUT':'44606', 'NIFTY 07 JUL 23750 CALL':'44607', 'NIFTY 07 JUL 23750 PUT':'44608', 
'NIFTY 07 JUL 23800 CALL':'44612', 'NIFTY 07 JUL 23800 PUT':'44613', 'NIFTY 07 JUL 23850 CALL':'44614', 'NIFTY 07 JUL 23850 PUT':'44615', 
'NIFTY 07 JUL 23900 CALL':'44616', 'NIFTY 07 JUL 23900 PUT':'44617', 'NIFTY 07 JUL 23950 CALL':'44618', 'NIFTY 07 JUL 23950 PUT':'44619', 
'NIFTY 07 JUL 24000 CALL':'44620', 'NIFTY 07 JUL 24000 PUT':'44621', 'NIFTY 07 JUL 24050 CALL':'44622', 'NIFTY 07 JUL 24050 PUT':'44623', 
'NIFTY 07 JUL 24100 CALL':'44633', 'NIFTY 07 JUL 24100 PUT':'44634', 'NIFTY 07 JUL 24150 CALL':'44635', 'NIFTY 07 JUL 24150 PUT':'44639', 
'NIFTY 07 JUL 24200 CALL':'44640', 'NIFTY 07 JUL 24200 PUT':'44641', 'NIFTY 07 JUL 24250 CALL':'44642', 'NIFTY 07 JUL 24250 PUT':'44643', 
'NIFTY 07 JUL 24300 CALL':'44645', 'NIFTY 07 JUL 24300 PUT':'44646', 'NIFTY 07 JUL 24350 CALL':'44649', 'NIFTY 07 JUL 24350 PUT':'44651', 
'NIFTY 07 JUL 24400 CALL':'44654', 'NIFTY 07 JUL 24400 PUT':'44655', 'NIFTY 07 JUL 24450 CALL':'44660', 'NIFTY 07 JUL 24450 PUT':'44661', 
'NIFTY 07 JUL 24500 CALL':'44662', 'NIFTY 07 JUL 24500 PUT':'44663'
}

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
    today = datetime.datetime.now().date().strftime("%Y-%m-%d")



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

def get_intraday_data(secid:str, interval:int):
    data = {}

    while True:
        data = Initial.conn_object().intraday_minute_data(secid, "NSE_FNO", "OPTIDX", Initial.today, Initial.today, interval)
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

def fno_buy_both():  
    # strike_price call/put strike_diff lot_size
    #NIFTY 07 JUL 24300 CALL
    call_str = f'NIFTY {EXPIRY_CUR} {CALL_STRIKE} CALL'
    put_str = f'NIFTY {EXPIRY_CUR} {PUT_STRIKE} PUT'
    call_id = FNO_DICT[call_str]
    put_id = FNO_DICT[put_str]
    starttime = datetime.datetime.now()
    somoy_145910 = starttime.replace(hour=14, minute=59, second=10, microsecond=0)
    somoy_150001 = starttime.replace(hour=15, minute=00, second=1, microsecond=0)

    while True :
        ekhon = datetime.datetime.now()
        if starttime < somoy_145910 :
            print("Wait till 14:59:20. Exiting...")
            exit()
        elif ekhon > somoy_145910 and ekhon < somoy_150001 :
            print("-", end="")
            time.sleep(.8)
        else:
            break

    call_1 = get_intraday_data(call_id, 1)
    put_1 = get_intraday_data(put_id, 1)

    # call_atr = get_atr(call_1)
    # put_atr = get_atr(put_1)

    call_ltp = call_1['close'][-1]
    call_SL = call_ltp - 4
    #call_target = call_ltp + 3*call_atr
    call_target = call_ltp + 30
    
    put_ltp = put_1['close'][-1]
    put_SL = put_ltp - 4
    #put_target = put_ltp + 3*put_atr
    put_target = put_ltp + 30

    #--------------------
    #   Placing Order   |
    #--------------------
    REST_super_order(call_id, 65, call_target, call_SL)
    REST_super_order(put_id, 65, put_target, put_SL)

fno_buy_both()