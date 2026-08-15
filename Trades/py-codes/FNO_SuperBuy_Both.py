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
import Indication
import dhanhq
from dhanhq import DhanContext

#import subprocess
#subprocess.run(["python","instrument_file_write.py"])   # get list of OPTION-SEC_ID
#exit()

# buy FNO for both sides with SL, one will take loss and other will ride the up-trend
# py FNO_SuperBuy_Both NSElevel(25000) put/call/PUT/CALL/p/c/P/C LOT

class Initial :
    client_code = "1101185795"
    #token_id = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzU4OTQ1OTUwLCJ0b2tlbkNvbnN1bWVyVHlwZSI6IlNFTEYiLCJ3ZWJob29rVXJsIjoiIiwiZGhhbkNsaWVudElkIjoiMTEwMTE4NTc5NSJ9.po_lJPbRDKESQ7RB_1zAJjhjdeoPPHAvBFC46yKi9Jjo-Np7sGrtwYSGRHDDFay68W6jYqzKaTT6NKItE4-GUg"
    token_id = Stock_List.Dhan_access.token_id

    def conn_object():
        try:
            # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
            dhan_context = DhanContext(Initial.client_code, Initial.token_id)
            connection_object = dhanhq.dhanhq(dhan_context)
            return connection_object
        except Exception as e:
            print("FNO SuperBuy # conn_object #", e)

    lot_size = 75

    watchlist = { 'NIFTY':'13',
                  'NIFTY 10 MAR 24650 CALL':'45515', 'NIFTY 10 MAR 24650 PUT':'45516', 'NIFTY 10 MAR 24700 CALL':'45517', 'NIFTY 10 MAR 24700 PUT':'45518',
'NIFTY 10 MAR 24750 CALL':'45519', 'NIFTY 10 MAR 24750 PUT':'45520', 'NIFTY 10 MAR 24800 CALL':'45522', 'NIFTY 10 MAR 24800 PUT':'45526',
'NIFTY 10 MAR 24850 CALL':'45527', 'NIFTY 10 MAR 24850 PUT':'45531', 'NIFTY 10 MAR 24900 CALL':'45532', 'NIFTY 10 MAR 24900 PUT':'45534',
'NIFTY 10 MAR 24950 CALL':'45535', 'NIFTY 10 MAR 24950 PUT':'45538', 'NIFTY 10 MAR 25000 CALL':'45539', 'NIFTY 10 MAR 25000 PUT':'45540',
'NIFTY 10 MAR 25050 CALL':'45541', 'NIFTY 10 MAR 25050 PUT':'45542', 'NIFTY 10 MAR 25100 CALL':'45543', 'NIFTY 10 MAR 25100 PUT':'45547',
'NIFTY 10 MAR 25150 CALL':'45548', 'NIFTY 10 MAR 25150 PUT':'45552', 'NIFTY 10 MAR 25200 CALL':'45553', 'NIFTY 10 MAR 25200 PUT':'45556',
'NIFTY 10 MAR 25250 CALL':'45557', 'NIFTY 10 MAR 25250 PUT':'45558', 'NIFTY 10 MAR 25300 CALL':'45559', 'NIFTY 10 MAR 25300 PUT':'45560',
'NIFTY 10 MAR 25350 CALL':'45561', 'NIFTY 10 MAR 25350 PUT':'45562', 'NIFTY 10 MAR 25400 CALL':'45563', 'NIFTY 10 MAR 25400 PUT':'45564',
'NIFTY 10 MAR 25450 CALL':'45565', 'NIFTY 10 MAR 25450 PUT':'45566', 'NIFTY 10 MAR 25500 CALL':'45569', 'NIFTY 10 MAR 25500 PUT':'45570',
'NIFTY 10 MAR 25550 CALL':'45571', 'NIFTY 10 MAR 25550 PUT':'45576', 'NIFTY 10 MAR 25600 CALL':'45577', 'NIFTY 10 MAR 25600 PUT':'45578',
'NIFTY 10 MAR 25650 CALL':'45579', 'NIFTY 10 MAR 25650 PUT':'45584', 'NIFTY 10 MAR 25700 CALL':'45585', 'NIFTY 10 MAR 25700 PUT':'45596',
'NIFTY 10 MAR 25750 CALL':'45597', 'NIFTY 10 MAR 25750 PUT':'45614'
}

class Tues_day :

    currenttime = datetime.datetime.now()
    yes_date = (currenttime - timedelta(days=4)).strftime("%Y-%m-%d")
    to_date = currenttime.strftime("%Y-%m-%d")

    Tues_holiday = ["2025-04-10", "2025-05-01", "2025-10-21", "2025-12-25"]

    weekdaynum = currenttime.weekday()

    daydiff = (1 - weekdaynum) % 7
    daydiff = daydiff or 7

    thistuesday = currenttime + timedelta(days=(daydiff))  # calculate next Thursday
    nexttuesday = thistuesday + timedelta(days=7)
    if thistuesday in Tues_holiday:
        nexttuesday = nexttuesday - timedelta(days=1)

    # NIFTY 13 FEB 23900 PUT
    def opt_string(strikeprice:float):
        call_strike = 0
        put_strike = 0
        strike = round((float(strikeprice) / 50), 0) * 50
        strike = int(strike)

        if Tues_day.weekdaynum == 2 :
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
        "productType": "INTRADAY",
        "orderType": "MARKET",
        "securityId": sec_id,
        "quantity": qty,
        "price": 0,
        "targetPrice": target,
        "stopLossPrice": SL,
        "trailingJump": 0.5
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code ==200:
        print("FNO SuperBuy Both # Order placed : ", response.json())
    else:
        print("FNO SuperBuy Both # failed order : ", response.status_code, " $-$ ", response.text)


def resample_chart(chart:dict, tm:str):
    chart_df = pd.DataFrame(chart)

    chart_df['timestamp'] = chart_df['timestamp'].apply(lambda x: datetime.datetime.fromtimestamp(x))
    #chart_df['timestamp'] = pd.to_datetime(chart_df['timestamp'], unit='s')
    chart_df.set_index('timestamp', inplace=True)
    earliesttime = chart_df.index.min()  # get minimum value of index

    sample_df = chart_df.resample(rule=tm, origin=earliesttime).agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
        'volume': 'sum'
    })

    #sample_df.reset_index(inplace=True)  # if removed, it will fail in Indication.candle_cross_indication
    sample_df.dropna(inplace=True)  # remove all rows with any NaN values
    #sample = sample_df.to_dict()
    del chart
    #del daychart_df
    return sample_df
# End of resample_chart(chart:dict, tm:str)

def get_intraday_data(symbol:str):
    data = {}
    secid = Initial.watchlist[symbol]
    while True:
        data = Initial.conn_object().intraday_minute_data(secid, "NSE_FNO", "OPTIDX", Tues_day.yes_date, Tues_day.to_date, 5)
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


def get_roc(closes:list):
    roc_str = "-"
    roc10 = ta.ROC(closes, timeperiod=10)
    roc10_l = round(roc10[-1],2)
    roc21 = ta.ROC(closes, timeperiod=21)
    roc21_l = round(roc21[-1],2)
    roc45 = ta.ROC(closes, timeperiod=45)
    roc45_l = round(roc45[-1],2)

    roc_str = f'ROC10:{roc10_l}; ROC21:{roc21_l}; ROC45:{roc45_l}'
    return roc_str
#End of get_roc(closes:list)

def get_indicators(data:pd.DataFrame):
    closes_np = pd.Series(data['close'].values.tolist()).to_numpy()

    ema_5p, ema_10p, ema_20p, ema_50, ema_200, ltp_crs, ema_crs = Indication.ema_crossed(closes_np)
    bb_h, bb_m, bb_l = ta.BBANDS(closes_np, timeperiod=21)
    #ema21 = ta.EMA(closes_np, timeperiod=21)
    #engulf_str = Engulfing_Pattern(candles, ema21.tolist(), bb_l.tolist()) if len(candles['Open']) > 21 else "-"
    RSI, RSI_chng, RSI_ma_cross = Indication.RSI_indicator((closes_np))
    roc_str = get_roc(closes_np)

    bb_h_str = str(round(bb_h[-1],2))
    bb_l_str = str(round(bb_l[-1],2))
    rsi_str = f'{round(RSI,2)}; {RSI_ma_cross}'

    return (data['close'].iloc[-1], bb_h_str, bb_l_str, ema_crs, rsi_str, roc_str)
# End of get_indicators(data:pd.DataFrame)

def get_strike_lot(strk_prc:int, call_put:str, strk_diff:int, lot_amt:int) :
    primary_strk = strk_prc
    secodary_strk = strk_prc - strk_diff
    primary_lot = max(2, lot_amt) * Initial.lot_size
    secondary_lot = (max(2, lot_amt) - 2) * Initial.lot_size

    if call_put.upper() == "C" or call_put.upper() == "CALL":
        return (primary_strk, secodary_strk, primary_lot, secondary_lot)
    else:
        return (secodary_strk, primary_strk, secondary_lot, primary_lot)

# End of get_strike_lot(strk_prc:int, call_put:str, strk_diff:int, lot_amt:int)

def fno_buy_both():  # strike_price call/put strike_diff lot_size
    if len(sys.argv) < 3 or int(sys.argv[1]) % 50 != 0 :
        print("FNO SuperBuy Both # missing arguments : strike_price call/put strike_diff(*optional) lot_count(*optional) ")
        exit()

    call_strk, put_strk, call_lot, put_lot = get_strike_lot(int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))

    call_str = Tues_day.opt_string(call_strk) + " CALL"
    put_str = Tues_day.opt_string(put_strk) + " PUT"

    print(call_str, put_str)
    #exit()
    nse_5_whole = Initial.conn_object().intraday_minute_data('13', "IDX_I", "INDEX", Tues_day.yes_date, Tues_day.to_date, 5)
    nse_5 = nse_5_whole['data']
    nse_15_df = resample_chart(nse_5, "15min")
    call_5 = get_intraday_data(call_str)
    call_15_df = resample_chart(call_5, "15min")
    put_5 = get_intraday_data(put_str)
    put_15_df = resample_chart(put_5, "15min")

    while True:
        # (data['close'][-1], bb_h_str, bb_l_str, ema_crs, rsi_str, roc_str)
        nse5_ltp, nse5_bb_h, nse5_bb_l, nse5_ema_crs, nse5_rsi, nse5_roc = get_indicators(pd.DataFrame(nse_5))
        nse15_ltp, nse15_bb_h, nse15_bb_l, nse15_ema_crs, nse15_rsi, nse15_roc = get_indicators(nse_15_df)
        call5_ltp, call5_bb_h, call5_bb_l, call5_ema_crs, call5_rsi, call5_roc = get_indicators(pd.DataFrame(call_5))
        call15_ltp, call15_bb_h, call15_bb_l, call15_ema_crs, call15_rsi, call15_roc = get_indicators(call_15_df)
        put5_ltp, put5_bb_h, put5_bb_l, put5_ema_crs, put5_rsi, put5_roc = get_indicators(pd.DataFrame(put_5))
        put15_ltp, put15_bb_h, put15_bb_l, put15_ema_crs, put15_rsi, put15_roc = get_indicators(put_15_df)

        call_prc = call_5['close'][-1]
        call_SL = min(call_5['low'][-2], call_5['low'][-1] * 0.987)
        call_SL = round(call_SL, 2)
        call_rrr = f'{round(float(call5_bb_h) - call5_ltp)} / {round(call5_ltp - call_SL)}'
        put_prc = put_5['close'][-1]
        put_SL = min(put_5['low'][-2], put_5['low'][-1] * 0.987)
        put_SL = round(put_SL, 2)
        put_rrr = f'{round(float(put5_bb_h) - put5_ltp)} / {round(put5_ltp - put_SL)}'

        # print("FNO SuperBuy Both # call_SL:", call_SL, " put_SL:", put_SL)
        # call_target = call_chart1min_df['close'].iloc[-1] * 1.5
        call_target = float(call5_bb_h)
        # put_target = put_chart1min_df['close'].iloc[-1] * 1.5
        put_target = float(put5_bb_h)

        print(call_str, ":", " Call Lot:", call_lot, " Price:", call_prc, "Call Target:", call_target, "Call SL", call_SL)
        print(put_str, ":", " Put Lot:", put_lot, " Price:", put_prc, "Put Target", put_target, "Put SL", put_SL)

        print(f'\t====NIFTY 50 ==== | ===={call_str}==== | ====={put_str}========')
        print(f'RRR \t\t : Call RRR {call_rrr} **** | Put RRR {put_rrr}')
        print(f'EMA_Crs_5\t:{nse5_ema_crs} \t | \t {call5_ema_crs} \t | \t {put5_ema_crs}')
        print(f'EMA_Crs_15\t:{nse15_ema_crs} \t | \t {call15_ema_crs} \t | \t {put15_ema_crs}')
        print(f'RSI_5\t\t:{nse5_rsi} \t | \t{call5_rsi} \t | \t {put5_rsi}')
        print(f'RSI_15\t\t:{nse15_rsi} \t | \t {call15_rsi} \t | \t {put15_rsi}')
        print(f'ROC_5\t:{nse5_roc}\t|\t{call5_roc}\t|\t{put5_roc}')
        print(f'ROC_15\t:{nse15_roc}\t|\t{call15_roc}\t|\t{put15_roc}')

        takeTrade = input("Want ot take trade : _ ")
        if takeTrade.upper() == 'N':
            continue
        elif takeTrade.upper() == 'Y':
            break
        else:
            exit()

    #takeTrade = 'N'

    if takeTrade.upper() == 'Y' :
        call_id = Initial.watchlist[call_str]
        put_id = Initial.watchlist[put_str]
        #call_ord_id, call_ord_status = place_super_order(call_sec_id, call_lot, call_target, call_SL)
        REST_super_order(call_id, call_lot, call_target, call_SL)
        # put_ord_id, put_ord_status = place_super_order(put_sec_id, put_lot, put_target, put_SL)
        REST_super_order(put_id, put_lot, put_target, put_SL)
        # print("FNO SuperBuy Both #", call_ord_id, put_ord_id)
    elif takeTrade.upper() == 'E':
        exit()


fno_buy_both() # 25100 c 200 6; strikePrice, put/call, strikeDiff, lotSize
