import datetime
import Stock_List
import requests
import dhanhq
from dhanhq import DhanContext
import sys
import time

#import subprocess
#subprocess.run(["python","instrument_file_write.py"])   # get list of OPTION-SEC_ID
#exit()

# buy FNO for both sides with SL, one will take loss and other will ride the up-trend
# py FNO_SuperBuy_Both NSElevel(25000) put/call/PUT/CALL/p/c/P/C LOT

class Initial :
    client_code = "1101185795"
    #token_id = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzU4OTQ1OTUwLCJ0b2tlbkNvbnN1bWVyVHlwZSI6IlNFTEYiLCJ3ZWJob29rVXJsIjoiIiwiZGhhbkNsaWVudElkIjoiMTEwMTE4NTc5NSJ9.po_lJPbRDKESQ7RB_1zAJjhjdeoPPHAvBFC46yKi9Jjo-Np7sGrtwYSGRHDDFay68W6jYqzKaTT6NKItE4-GUg"
    token_id = Stock_List.Dhan_access.token_id

    currenttime= datetime.datetime.now()
    time915 = currenttime.replace(hour=9, minute=14, second=58, microsecond=0)

    def conn_object():
        try:
            # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
            dhan_context = DhanContext(Initial.client_code, Initial.token_id)
            connection_object = dhanhq.dhanhq(dhan_context)
            return connection_object
        except Exception as e:
            print("Super_Buy_Sell_Stock # conn_object #", e)


def REST_super_order(sec_id:str, buy_sell:str, target:float, SL:float, TSL:float, qty:int):
    #curl --request POST \
    url = "https://api.dhan.co/v2/super/orders"
    headers = {
        'Content-Type': 'application/json',
        'access-token': Initial.token_id,
        'client-id' : Initial.client_code
    }
    payload = {
        'dhanClientId' : Initial.client_code,
        'transactionType' : buy_sell,
        "exchangeSegment": "NSE_EQ",
        "productType": "INTRADAY",  #"MARGIN"
        "orderType": "MARKET",
        "securityId": sec_id,
        "quantity": qty,
        "price": 0,
        "targetPrice": target,
        "stopLossPrice": SL,
        "trailingJump": TSL,
        "afterMArketOrder": False,
        "amoTime": "Open"
    }
    
    am915 = Initial.currenttime.replace(hour=9, minute=15, second=4, microsecond=0)
    while True:
        timenow = datetime.datetime.now()
        if timenow < am915 :
            time.sleep(.1)
            print("#", end="")
            continue
        response = requests.post(url, headers=headers, json=payload)
        error_message = response.json().get('errorMessage', '') if response.status_code != 200 else ''
        #print("Super_Buy_Sell_Stock # Response Status Code:", response.status_code, " Error Message:", error_message)
        if response.status_code == 200:
            print("Super_Buy_Sell_Stock # Order placed : ", response.json())
            return response.status_code
            break
        elif response.status_code == 400 and error_message == "Market is Closed! Want to place an offline order?" :
        #elif Initial.currenttime < am915 :
                #print("Super_Buy_Sell_Stock # Market is closed, retrying in 30 seconds...",  response.text)
                print(".", end="")
                time.sleep(0.25)
                continue
        else:
            print("Super_Buy_Sell_Stock # failed order : ", response.status_code, " $-$ ", response.text)
            return response.status_code
            break

# end of REST_super_order(sec_id:str, buy_sell:str, qty:int, target:float, SL:float)

stock_dict = {     # (sec_id:str, buy_sell:str, target:float, SL:float, TSL:float, qty:int)
    'SYNGENE':['BUY', 597.85, 561.85, 0.25, 177]
              }
stock_rev = {

}

def call_order_func() :
    if len(sys.argv) > 6 :
        symbol = sys.argv[1].upper()
        try :
            sec_id = Stock_List.NIFTY_500_Dhan[symbol]
        except Exception as e:
            print("Super_Buy_Sell_Stock # Invalid Stock Symbol.", e)
            exit()
        buy_sell = sys.argv[2].upper()
        target = float(sys.argv[3])
        SL = float(sys.argv[4])
        TSL = float(sys.argv[5])
        qty = int(sys.argv[6])
        print(f"Super_Buy_Sell_Stock # Placing order for {symbol} - {sec_id} - {buy_sell} - Target:{target} - SL:{SL} - TSL:{TSL} - Qty:{qty}")
        #REST_super_order(sec_id, buy_sell, target, SL, TSL, qty)

    for symbol in stock_dict.keys():
        print(f"Super_Buy_Sell_Stock # Order to be placed for {symbol} - {stock_dict[symbol]}")

    inputyn = input("Type Y to confirm order placement : ")
    if inputyn.upper() == 'N':
        print("Super_Buy_Sell_Stock # Exiting without placing order.")
        exit()

    for symbol in stock_dict.keys():
        sec_id = Stock_List.NIFTY_500_Dhan[symbol]
        buy_sell = stock_dict[symbol][0]
        target = stock_dict[symbol][1]
        SL = stock_dict[symbol][2]
        TSL = stock_dict[symbol][3]
        qty = stock_dict[symbol][4]
        print(f"Super_Buy_Sell_Stock # Placing order for {symbol} - {sec_id} - {buy_sell} - Target:{target} - SL:{SL} - TSL:{TSL} - Qty:{qty}")
        res_code = REST_super_order(sec_id, buy_sell, target, SL, TSL, qty)
        if res_code != 200 and stock_rev != {}:
            buy_sell = stock_rev[symbol][0]
            target = stock_rev[symbol][1]
            SL = stock_rev[symbol][2]
            res_code = REST_super_order(sec_id, buy_sell, target, SL, TSL, qty)


    #print(f"Super_Buy_Sell_Stock # Placing order for {symbol} - {sec_id} - {buy_sell} - Target:{target} - SL:{SL} - TSL:{TSL} - Qty:{qty}")



call_order_func()
# End of call_order_func()
# Super_Buy_sell_Stock.py 'stock' buy/sell target SL TSL qty
# py Super_Buy_sell_Stock.py 'HAL' 'BUY' 4490 4410 1 25