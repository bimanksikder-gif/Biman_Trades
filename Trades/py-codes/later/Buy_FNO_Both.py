import time
from datetime import timedelta
import datetime
import Indication
import pandas as pd
import talib
import dhanhq
from dhanhq import DhanContext


watchlist = {
'NIFTY 04 NOV 25500 CALL':'47646', 'NIFTY 04 NOV 25500 PUT':'47647', 'NIFTY 04 NOV 25550 CALL':'47648', 'NIFTY 04 NOV 25550 PUT':'47651',
'NIFTY 04 NOV 25600 CALL':'47652', 'NIFTY 04 NOV 25600 PUT':'47659', 'NIFTY 04 NOV 25650 CALL':'47660', 'NIFTY 04 NOV 25650 PUT':'47663',
'NIFTY 04 NOV 25700 CALL':'47664', 'NIFTY 04 NOV 25700 PUT':'47667', 'NIFTY 04 NOV 25750 CALL':'47668', 'NIFTY 04 NOV 25750 PUT':'47669',
'NIFTY 04 NOV 25800 CALL':'47670', 'NIFTY 04 NOV 25800 PUT':'47671', 'NIFTY 04 NOV 25850 CALL':'47672', 'NIFTY 04 NOV 25850 PUT':'47675',
'NIFTY 04 NOV 25900 CALL':'47676', 'NIFTY 04 NOV 25900 PUT':'47677', 'NIFTY 04 NOV 25950 CALL':'47678', 'NIFTY 04 NOV 25950 PUT':'47679',
'NIFTY 04 NOV 26000 CALL':'47680', 'NIFTY 04 NOV 26000 PUT':'47691', 'NIFTY 04 NOV 26050 CALL':'47692', 'NIFTY 04 NOV 26050 PUT':'47693',
'NIFTY 04 NOV 26100 CALL':'47694', 'NIFTY 04 NOV 26100 PUT':'47698', 'NIFTY 04 NOV 26150 CALL':'47699', 'NIFTY 04 NOV 26150 PUT':'47705',
'NIFTY 04 NOV 26200 CALL':'47706', 'NIFTY 04 NOV 26200 PUT':'47707', 'NIFTY 04 NOV 26250 CALL':'47708', 'NIFTY 04 NOV 26250 PUT':'47709',
'NIFTY 04 NOV 26300 CALL':'47710', 'NIFTY 04 NOV 26300 PUT':'47721', 'NIFTY 04 NOV 26350 CALL':'47722', 'NIFTY 04 NOV 26350 PUT':'47725',
'NIFTY 04 NOV 26400 CALL':'47726', 'NIFTY 04 NOV 26400 PUT':'47727', 'NIFTY 04 NOV 26450 CALL':'47728', 'NIFTY 04 NOV 26450 PUT':'47731',
'NIFTY 04 NOV 26500 CALL':'47732', 'NIFTY 04 NOV 26500 PUT':'47735', 'NIFTY 04 NOV 26550 CALL':'47736', 'NIFTY 04 NOV 26550 PUT':'47737',
'NIFTY 04 NOV 26600 CALL':'47738', 'NIFTY 04 NOV 26600 PUT':'47743'
}

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMjQyMjA4LCJpYXQiOjE3NjExNTU4MDgsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.NNuT9FVT0K-nGgxHp9UsiAsPf1A3-0wlBhz05EzcEjRaihVrKcjmqU7IKbPlpGUsQYMJhXJOSGZxjk5fst9Ajg'
token_id = Dhan_access.token_id

class Initial:
    today = datetime.datetime.now()
    start_day = today - timedelta(days=71)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        con_obj = dhanhq.dhanhq(dhan_context)
    except Exception as e:
        print("Morning Trade # conn_object #", e)

class NSE_Strike :
    Thus_holiday = ["2025-04-10", "2025-05-01", "2025-10-02", "2025-12-25"]
    currenttime = datetime.datetime.now()
    weekdaynum = currenttime.weekday()

    daydiff = (1 - weekdaynum) % 7
    daydiff = daydiff or 7

    thistueday = currenttime + timedelta(days=(daydiff))  # calculate next Thursday
    nexttueday = thistueday + timedelta(days=7)

    if nexttueday in Thus_holiday:
        nexttueday = nexttueday - timedelta(days=1)

    def this_Tue(argument="noneed"):
        day = NSE_Strike.thistueday.strftime("%d %b").upper()
        return (day)

    def next_Tue(argument="noneed"):
        day = NSE_Strike.nexttueday.strftime("%d %b").upper()
        return (day)

    # NIFTY 13 FEB 23900 PUT
    yes_date = (currenttime - timedelta(days=3)).strftime("%Y-%m-%d")
    to_date = currenttime.strftime("%Y-%m-%d")
    #NSE_chart = conn_object().intraday_minute_data("13", "IDX_I", "INDEX", to_date, to_date, 15)
    NSE_chart = Initial.conn_object().historical_daily_data("13", "IDX_I", "INDEX", yes_date, to_date, 0)
    #VIX_chart = conn_object().intraday_minute_data("21", "IDX_I", "INDEX", to_date, to_date, 15)
    if NSE_chart['status'] == "failure" :
        print("Intraday_Base # NSE_Strike : ", NSE_chart['remarks'])
        exit()
    #VIX_latest = VIX_chart['data']['close'][-1]
    strike = round((NSE_chart['data']['close'][-1] / 50), 0) * 50
    strike = int(strike)


def BB_calculation(chart_df:list):
    bb_h, bb_l, bb_sign = Indication.BB_touch_bar(chart_df)
    if bb_h == "-":
        bb_h = 0.0
    entry = 0.0
    SL = 0.0
    if "down" in bb_sign :
        bb_body = float(bb_h) - float(bb_l)
        entry = float(bb_h) + bb_body*0.14
        SL = float(bb_h)

    return (float(bb_h), entry, SL)


def buy_FNO_both():
    nowtime = datetime.datetime.now()
    weekday = nowtime.weekday()
    if weekday == 3 :
        call, put, call_id, put_id = NSE_Strike.next_expiry_FNO()
    else :
        call, put, call_id, put_id = NSE_Strike.this_expiry_FNO()

def bb_touch_buy():
    conn = Initial.conn_object()
    call, put, call_id, put_id = NSE_Strike.this_expiry_FNO()
    print("Strat_BB_FNO_Buy # Call Opt=", call, ":", call_id, "; Put Opt=",put, ":", put_id)
    today_date = datetime.datetime.today()
    today_str = today_date.strftime("%Y-%m-%d")
    prev_date = (today_date - timedelta(days=3)).strftime("%Y-%m-%d")

    currenttime = datetime.datetime.now()
    marketstart = currenttime.replace(hour=9, minute=15, second=0, microsecond=0)
    time1050 = currenttime.replace(hour=10, minute=50, second=0, microsecond=0)
    time1215 = currenttime.replace(hour=12, minute=15, second=0, microsecond=0)
    time1515 = currenttime.replace(hour=12, minute=15, second=0, microsecond=0)

    while True:
        call_chart_df = conn.intraday_minute_data(call_id, "NSE_FNO", "OPTIDX", prev_date, today_str, 1)
        call_LTP = call_chart_df['close'].iloc[-1]
        call_p_LTP = call_chart_df['close'].iloc[-2]
        call_bb_h, call_bb_entry, call_bb_SL = BB_calculation(call_chart_df)

        if (call_LTP >= call_bb_entry) & (call_p_LTP >= call_bb_entry) :
            print("Strat_BB_FNO_Buy # place buy order with SL")
        else :
            put_chart_df = conn.intraday_minute_data(put_id, "NSE_FNO", "OPTIDX", prev_date, today_str, 1)
            put_LTP = call_chart_df['close'].iloc[-1]
            put_p_LTP = call_chart_df['close'].iloc[-2]
            put_bb_h, put_bb_entry, put_bb_SL = BB_calculation(put_chart_df)
            if (put_LTP >= put_bb_entry) & (put_p_LTP >= put_bb_entry):
                print("Strat_BB_FNO_Buy # place buy order with SL")
            break

        # if LTP >= entry, place buy order with SL order
        # if LTP < 65% of bb_body, break the loop, come out of the program
        if call_bb_SL == 0.0 :
            put_chart_df = conn.intraday_minute_data(put_id, "NSE_FNO", "OPTIDX", prev_date, today_str, 1)
            put_bb_h, put_bb_entry, put_bb_SL = BB_calculation(call_chart_df)
            if put_bb_SL == 0.0 :
                print("Strat_BB_FNO_Buy # going to sleep for 50 sec")
                time.sleep(50)
                continue
            else:
                break
        else:
            break

        put_bb_h, put_bb_entry, put_bb_SL = BB_calculation(put_chart_df)

    while True :
        call_chart1min_df = Initial.con_obj.get_min_data(call_id, "NSE_FNO", "OPTIDX", prev_date, today_str, 1)
        call_LTP = call_chart1min_df["close"].iloc[-1]

        #put_chart1min_df = API_calls.Get_Data.get_min_data(put_id, "NSE_FNO", "OPTIDX", prev_date, today_str, 1)
        put_chart1min_df = Initial.con_obj.get_min_data(put_id, "NSE_FNO", "OPTIDX", prev_date, today_str, 1)
        put_LTP = put_chart1min_df["close"].iloc[-1]

        #call_chart3min_df_numpy = (pd.Series(call_chart3min_df['close'])).to_numpy()
        #put_chart3min_df_numpy = (pd.Series(put_chart3min_df['close'])).to_numpy()

        #call_bb_h, call_bb_m, call_bb_l = talib.BBANDS(call_chart3min_df_numpy, timeperiod=21)
        call_bb_h, call_bb_l, call_bb_indication = Indication.BB_touch_bar(call_chart1min_df)

        #put_bb_h, put_bb_m, put_bb_l = talib.BBANDS(put_chart3min_df_numpy, timeperiod=21)
        put_bb_h, put_bb_l, put_bb_indication = Indication.BB_touch_bar(put_chart1min_df)

        if(call_bb_indication == "-" and put_bb_indication == "-"):
            print("BB Touch Buy : Both Indications are \"-\"")
            time.sleep(5)
            continue

        call_buy_price = 0.0
        call_SL_price = 0.0
        put_buy_price = 0.0
        put_SL_price = 0.0

        if (call_chart1min_df['open'].iloc[-1] > call_chart1min_df['close'].iloc[-2]):     #if gap up
            call_SL_price = call_chart1min_df['low'].iloc[-1]
        if (put_chart1min_df['open'].iloc[-1] > put_chart1min_df['close'].iloc[-2]):     #if gap up
            put_SL_price = call_chart1min_df['low'].iloc[-1]

        print("BB Touch Buy # ", symbol1, "Buy at=", call_buy_price, "SL=", call_SL_price, "call_indi=", call_bb_indication)
        print("BB Touch Buy # ", symbol2, "Buy at=", put_buy_price, "SL=", put_SL_price, ", put_indi=", put_bb_indication)
        #exit()

        #call_SL_price, call_LTP = Find_SL.get_intraday_SL_buy(call_id, instr_type)
        #put_SL_price, put_LTP = Find_SL.get_intraday_SL_buy(put_id, instr_type)

        buy_ord = {}
        if (call_bb_indication != "-"):
            call_bb_h = float(call_bb_h)
            call_bb_l = float(call_bb_l)
            call_buy_price = float(call_bb_h) + float(call_bb_h)*0.0125
            call_SL_price = float(call_bb_h) - float(call_bb_h)*0.0125
            print("BB Touch Buy #  ", symbol2, "Buy at=", call_buy_price, "SL=", call_SL_price, ", put_indi=", call_bb_indication)
            #if ((call_SL_price < call_LTP) and (call_LTP > call_bb_h)):
            if (call_LTP > call_bb_h):
                # (sec_id:str, ex_seg:str,  tr_type:str, qty:int, ord_type:str, prd_type:str, prc:float, trg_prc:float, dscl_qty:int, aft_mkt_ord:str, vldt:str)
                # for FNO, check lot size
                #print("BB Touch Buy - ", symbol1, "# SL=", call_SL_price, "LTP=", call_LTP, "call_bb_h=", call_bb_h)
                #continue
                #exit()
                buy_ord = API_calls.Orders.order_buy_SL(call_id, seg, "BUY", qty, "MARKET", "INTRADAY", 0, 0, 0,
                                                        "False", "DAY")
                print("BB Touch Buy - ", buy_ord)
                price_gap = round((call_LTP - call_SL_price), 2)
                Set_Trailing_StopLoss.run_trailing_SL(sec_id=call_id, ex_seg=seg, SLorderid=buy_ord['data']['orderId'],
                                                      prc_gap=price_gap, Trgr_prc=call_SL_price, qty=qty,
                                                      instr_type=instr_type)
                time.sleep(120)

        if (put_bb_indication != "-"):
            put_bb_h = float(put_bb_h)
            put_bb_l = float(put_bb_l)
            put_buy_price = float(put_bb_h) + float(put_bb_h) * 0.0125
            put_SL_price = float(put_bb_h) - float(put_bb_h) * 0.0125
            print("BB Touch Buy # ", symbol2, "Buy at=", put_buy_price, "SL=", put_SL_price, ", put_indi=", put_bb_indication)
            #if ((put_SL_price < put_LTP) and (put_LTP > put_bb_h)):
            if (put_LTP > put_bb_h):
                # (sec_id:str, ex_seg:str,  tr_type:str, qty:int, ord_type:str, prd_type:str, prc:float, trg_prc:float, dscl_qty:int, aft_mkt_ord:str, vldt:str)
                # for FNO, check lot size
                #print("BB Touch Buy - ", symbol2, " SL=", put_SL_price, "LTP=", put_LTP, "put_bb_h=", put_bb_h)
                #continue
                #exit()
                buy_ord = API_calls.Orders.order_buy_SL(put_id, seg, "BUY", qty, "MARKET", "INTRADAY", 0, 0, 0, "False",
                                                        "DAY")
                print("BB Touch Buy - ", buy_ord)
                price_gap = round((put_LTP - put_SL_price), 2)
                Set_Trailing_StopLoss.run_trailing_SL(sec_id=put_id, ex_seg=seg, SLorderid=buy_ord['data']['orderId'],
                                                      prc_gap=price_gap, Trgr_prc=put_SL_price, qty=qty,
                                                      instr_type=instr_type)
                time.sleep(120)

        print("BB Touch Buy : Not to take trade")
        time.sleep(2)

bb_touch_buy()