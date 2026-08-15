import Biman_Dhan_API_Calls as API_calls
import time
import pandas as pd
import requests

#client_code = "1101185795"
#token_id = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzU2MjY4MzQ1LCJ0b2tlbkNvbnN1bWVyVHlwZSI6IlNFTEYiLCJ3ZWJob29rVXJsIjoiIiwiZGhhbkNsaWVudElkIjoiMTEwMTE4NTc5NSJ9.Jr6crTixMADgTLVGfGsTUZBcVrvKUX9A4gSsFnd9XuTMAUdAIxbEuiGQtIYW0MwB2ThyfhwRDh2N60mUR26Lqg"

dhanClientId = API_calls.client_code
token_id = API_calls.token_id
#print(token_id)
#exit()

def modify_SINGLE_gtt_SL(order_id:str, qty:int, SL_prc:float):

    url = "https://api.dhan.co/v2/super/orders"
    headers = {
        'Content-Type': 'application/json',
        'access-token': token_id,
        'client-id': dhanClientId
    }

    payload = {
        "dhanClientId": dhanClientId,
        "orderId": "5132208051112",
        "orderFlag": "SINGLE",
        "orderType": "LIMIT",
        "legName": "TARGET_LEG",  # STOP_LOSS_LEG
        "quantity": 15,
        "price": 1421,
        "disclosedQuantity":1,
        "triggerPrice": 1420,
        "validity": "DAY"  # IOC
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code ==200:
        print("FNO SuperBuy Both # Order place : ", response.json())
    else:
        print("FNO SuperBuy Both # failed order : ", response.status_code, " $-$ ", response.text)


def create_gtt_SL(sec_id:str, qty:int, SL_price:float):

    url = "https://api.dhan.co/v2/super/orders"
    headers = {
        'Content-Type': 'application/json',
        'access-token': token_id,
        'client-id' : dhanClientId
    }

    payload = {
        "dhanClientId": "1000000132",
        "correlationId": "",
        "orderFlag": "OCO", # SINGLE
        "transactionType": "BUY", # SELL
        "exchangeSegment": "NSE_EQ",
        "productType": "CNC",
        "orderType": "LIMIT",
        "validity": "DAY",
        "securityId": "1333",
        "quantity": 5,
        "disclosedQuantity": 1,
        "price": 1428,
        "triggerPrice": 1427,
        "price1": 1420,
        "triggerPrice1": 1419,
        "quantity1": 10
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code ==200:
        print("FNO SuperBuy Both # Order place : ", response.json())
    else:
        print("FNO SuperBuy Both # failed order : ", response.status_code, " $-$ ", response.text)


def find_SL(sec_id):
    print("Ekhanei SL khujbo")
    # previous-day low, if prev-high above BB-H then SL=max(pre-close,BB-H), if close above BB-H, SL=close


def dhan_gtt_SL():

    hold = API_calls.conn_object().get_holdings()
    hold_count = len(hold["data"])

    if hold_count == 0 :
        print("No holdings as of now. Exiting...")
        exit()
    hold_data_df = pd.DataFrame(hold['data'])

    curr_GTT = API_calls.conn_object().get_forever()
    curr_GTT_data_df = {}
    try :
        curr_GTT_data_df = pd.DataFrame(curr_GTT["data"])
    except ValueError :
        print("No recent Forever/GTT orders")

    for i in range(0, hold_count-1) :
        if (holdQty := int(hold_data_df["totalQty"].iloc[i])) < 2 :    # if quantity of forever order is less than 2, then ignore
            print("Inside hold total quantity # ", hold_data_df["tradingSymbol"].iloc[i], " - Qty :", hold_data_df["totalQty"].iloc[i])
            continue

        #gtt_ord_index = curr_GTT_data_df[curr_GTT_data_df['securityId'] == hold_data_df["securityId"].iloc[i]].index
        gtt_ord_index = curr_GTT_data_df[curr_GTT_data_df['securityId'] == hold_data_df["securityId"].iloc[i]].index
        print("Length of index :", hold_data_df["tradingSymbol"].iloc[i], " - ", len(gtt_ord_index))
        gtt_ord_id = ""
        if len(gtt_ord_index) == 0:
            print("Create GTT Order : ", hold_data_df["tradingSymbol"].iloc[i])
            continue
        if (n:=len(gtt_ord_index)) > 0 :  # to find accurate GTT order id
            print("Length of index :", n)
            for j in range(0, n):
                if (curr_GTT_data_df["orderType"].iloc[j]=="SINGLE") and (curr_GTT_data_df["transactionType"].iloc[j]=="SELL") and (curr_GTT_data_df["legName"].iloc[j]=="STOP_LOSS_LEG") :
                    gtt_ord_id = curr_GTT_data_df["orderId"].iloc[j]
                    current_SL = curr_GTT_data_df["triggerPrice"].iloc[j]
                    print("Modify GTT Order :", gtt_ord_id)
        if gtt_ord_id == "" :
            print("Accurate order missing - Create GTT Order : ", hold_data_df["tradingSymbol"].iloc[i])


dhan_gtt_SL()