import datetime
#from datetime import timedelta
import dhanhq as dh
from dhanhq import DhanContext
import Stock_List
import sys
import math
from scipy.stats import norm

'''
This script is to find the opening price of FNO of ATM's and positions in hold
Execute this script after 9:08 am
1. Get LTP of NSE
2. Get Greeks from from OptionChain and prepare opening price of OPTIONS or ATM and positions
'''

fno_dict = {
'NIFTY':'13',
'NIFTY 24 MAR 22600 CALL':'62498', 'NIFTY 24 MAR 22600 PUT':'62499', 'NIFTY 24 MAR 22650 CALL':'62508', 'NIFTY 24 MAR 22650 PUT':'62509',
'NIFTY 24 MAR 22700 CALL':'62555', 'NIFTY 24 MAR 22700 PUT':'62556', 'NIFTY 24 MAR 22750 CALL':'62557', 'NIFTY 24 MAR 22750 PUT':'62561',
'NIFTY 24 MAR 22800 CALL':'62562', 'NIFTY 24 MAR 22800 PUT':'62563', 'NIFTY 24 MAR 22850 CALL':'62564', 'NIFTY 24 MAR 22850 PUT':'62565',
'NIFTY 24 MAR 22900 CALL':'62566', 'NIFTY 24 MAR 22900 PUT':'62567', 'NIFTY 24 MAR 22950 CALL':'62568', 'NIFTY 24 MAR 22950 PUT':'62569',
'NIFTY 24 MAR 23000 CALL':'62570', 'NIFTY 24 MAR 23000 PUT':'62571', 'NIFTY 24 MAR 23050 CALL':'62572', 'NIFTY 24 MAR 23050 PUT':'62574',
'NIFTY 24 MAR 23100 CALL':'62575', 'NIFTY 24 MAR 23100 PUT':'62577', 'NIFTY 24 MAR 23150 CALL':'62578', 'NIFTY 24 MAR 23150 PUT':'62579',
'NIFTY 24 MAR 23200 CALL':'62580', 'NIFTY 24 MAR 23200 PUT':'62581', 'NIFTY 24 MAR 23250 CALL':'62582', 'NIFTY 24 MAR 23250 PUT':'62587',
'NIFTY 24 MAR 23300 CALL':'62588', 'NIFTY 24 MAR 23300 PUT':'62589', 'NIFTY 24 MAR 23350 CALL':'62590', 'NIFTY 24 MAR 23350 PUT':'62591',
'NIFTY 24 MAR 23400 CALL':'62592', 'NIFTY 24 MAR 23400 PUT':'62593', 'NIFTY 24 MAR 23450 CALL':'62594', 'NIFTY 24 MAR 23450 PUT':'62595',
'NIFTY 24 MAR 23500 CALL':'62596', 'NIFTY 24 MAR 23500 PUT':'62597', 'NIFTY 24 MAR 23550 CALL':'62598', 'NIFTY 24 MAR 23550 PUT':'62599',
'NIFTY 24 MAR 23600 CALL':'62600', 'NIFTY 24 MAR 23600 PUT':'62601', 'NIFTY 24 MAR 23650 CALL':'62602', 'NIFTY 24 MAR 23650 PUT':'62604',
'NIFTY 24 MAR 23700 CALL':'62605', 'NIFTY 24 MAR 23700 PUT':'62606',
'NIFTY 24 MAR 23750 CALL':'62607', 'NIFTY 24 MAR 23750 PUT':'62608', 'NIFTY 24 MAR 23800 CALL':'62609', 'NIFTY 24 MAR 23800 PUT':'62615',
'NIFTY 24 MAR 23850 CALL':'62616', 'NIFTY 24 MAR 23850 PUT':'62617', 'NIFTY 24 MAR 23900 CALL':'62618', 'NIFTY 24 MAR 23900 PUT':'62619',
'NIFTY 24 MAR 23950 CALL':'62620', 'NIFTY 24 MAR 23950 PUT':'62621', 'NIFTY 24 MAR 24000 CALL':'62622', 'NIFTY 24 MAR 24000 PUT':'62623',
'NIFTY 24 MAR 24050 CALL':'62624', 'NIFTY 24 MAR 24050 PUT':'62625', 'NIFTY 24 MAR 24100 CALL':'62630', 'NIFTY 24 MAR 24100 PUT':'62641',
'NIFTY 24 MAR 24150 CALL':'62642', 'NIFTY 24 MAR 24150 PUT':'62643','NIFTY 24 MAR 24200 CALL':'62644', 'NIFTY 24 MAR 24200 PUT':'62645',
'NIFTY 24 MAR 24250 CALL':'62646', 'NIFTY 24 MAR 24250 PUT':'62647', 'NIFTY 24 MAR 24300 CALL':'62648', 'NIFTY 24 MAR 24300 PUT':'62659',
'NIFTY 24 MAR 24350 CALL':'62660', 'NIFTY 24 MAR 24350 PUT':'62661'
}


class Initial :
    today = datetime.datetime.now()
    today_str = today.strftime("%Y%m%d")
    yesterday = today - datetime.timedelta(days=3)
    yesterday_str = yesterday.strftime("%Y%m%d")

    client_id = "1101185795"
    #token_id = ""
    token_id = Stock_List.Dhan_access.token_id

    try :
        dhan_context = DhanContext(client_id, token_id)
        con_obj = dh.dhanhq(dhan_context)

    except Exception as e :
        print("FNO_PriceAt915 # Kichhu ekta kaaj korchhe na : ", e)

# End of class Initial

def position_kiki():
    #'NIFTY 17 MAR 23300 CALL': '57723'
    ki_pathabo = {}
    pos_dict = Initial.con_obj.get_positions()
    position_data = pos_dict['data']
    for item in position_data:
        if item['positionType'] != 'CLOSED' and item['exchangeSegment'] == 'NSE_FNO':
            print(item['tradingSymbol'], " : ", item['securityId'], " : ", item['netQty'], " : ", item['drvExpiryDate'])
            print(item['exchangeSegment'], " : ", item['productType'], " : ", item['drvOptionType'], " : ", item['drvStrikePrice'])
            opt=""
            #expiry_date = datetime.datetime.strptime(item['drvExpiryDate'], '%Y-%m-%d %H:%M:%S').date()
            expiry_date = datetime.datetime.strptime(item['drvExpiryDate'], '%Y-%m-%d').date()
            expiry = expiry_date.strftime("%d %b").upper()
            strk = str(item['drvStrikePrice']).split(".")[0]
            opt = f'NIFTY {expiry} {strk} {item['drvOptionType']}'
            #print(item.keys())
            print(opt)
            ki_pathabo.update({opt:{'sec_id':item['securityId'], 'strike':strk, 'call_put':item['drvOptionType'], 'expiry':expiry_date.strftime('%Y-%m-%d') }})
            #'exchangeSegment', 'productType', 'netQty', 'drvExpiryDate',
    print(ki_pathabo)

    return ki_pathabo

# End of position_kiki()
#position_kiki()

def expiry():
    holiday_list = ['2026-03-03', '2026-03-31', '2026-04-14', '2026-10-20', '2026-11-10', '2026-11-24']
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

    #expiry_str = expiry_date.strftime("%d %b").upper()
    return expiry_date
# End of expiry()

def nse_spot():
    nse_dhan_data = Initial.con_obj.intraday_minute_data("13", "IDX_I", "INDEX", Initial.yesterday_str,
                                                         Initial.today_str, 15)
    if nse_dhan_data.get('status') == 'success':
        # nse_data = nse_dhan_data['data']
        ltp_nse = nse_dhan_data['data']['close'][-1]
    elif (nse_dhan_data['remarks']['error_type'] == 'Invalid_Authentication'):
        print(f'FNO_PriceAt915 # Dhan API link has expired - get new Token_id')
        exit()
    else:
        print(f'FNO_PriceAt915 # ', nse_dhan_data['remarks']['error_message'])
        exit()

    return ltp_nse
# End of nse_spot()

def ashol_func(argument="noneed"):
    expiry_day = expiry()
    curr_date = datetime.datetime.now()
    day_diff = (expiry_day - curr_date).days

    if expiry_day < curr_date :
        print("Line 81 : Expiry date is less than today", expiry_day)
        exit()
    #option_chain = Initial.con_obj.option_chain (13, "IDX_I", "2026-03-17")
    nse_ltp = 0
    if len(sys.argv) > 1 :
        nse_ltp = int(sys.argv[1])
    print("Line 129 : NSE Spot from command line",nse_ltp)
    option_chain = Initial.con_obj.option_chain (13, "IDX_I", expiry_day.strftime("%Y-%m-%d"))
    #{     "UnderlyingScrip":13, "UnderlyingSeg":"IDX_I", "Expiry":"2024-10-31" }
    #print(option_chain)
    #exit()
    if option_chain['status'] == 'success':
        nse_ltp = option_chain['data']['data']['last_price'] if nse_ltp == 0 else nse_ltp
    else:
        #option_chain['status'] != 'success':
        print("FNO_PriceAt915 # Line 136 : No Option Chain data")
        nse_ltp = nse_spot() if nse_ltp == 0 else nse_ltp
        print(f'Line 138 : NSE spot price : {nse_ltp}')

    r = nse_ltp % 50
    call_strk = (nse_ltp - r) if r > 25 else (nse_ltp - r - 50)
    put_strk = call_strk + 100
    expiry_str = expiry_day.strftime("%d %b").upper()

    call_opt = f'NIFTY {expiry_str} {int(call_strk)} CALL'
    put_opt = f'NIFTY {expiry_str} {int(put_strk)} PUT'
    print(f'ATMs : {call_opt} -::- {put_opt}')

    atm_chain_dict = {}  # {opt:{'sec_id':item['securityId'], 'strike':strk, 'call_put':item['drvOptionType'], 'expiry':expiry_date.strftime('%Y-%m-%d') }}
    atm_chain_dict.update({call_opt:{'sec_id':fno_dict[call_opt],'strike':call_strk, 'call_put':'ce'}})
    atm_chain_dict.update({put_opt:{'sec_id':fno_dict[put_opt], 'strike':put_strk, 'call_put':'pe'}})

    def opt_price(secid:str, strike:int, c_p:str, spot:int, time_to_expiry:float):
        #strike = int(strike)
        risk_free_rate = 0.06
        time_to_expiry = 8/365

        secid = option_chain['data']['data']['oc'][f'{int(strike)}.000000'][c_p]['security_id']
        oi = option_chain['data']['data']['oc'][f'{int(strike)}.000000'][c_p]['oi']
        vol = option_chain['data']['data']['oc'][f'{int(strike)}.000000'][c_p]['volume']
        delta = option_chain['data']['data']['oc'][f'{int(strike)}.000000'][c_p]['greeks']['delta']
        theta = option_chain['data']['data']['oc'][f'{int(strike)}.000000'][c_p]['greeks']['theta']
        gamma = option_chain['data']['data']['oc'][f'{int(strike)}.000000'][c_p]['greeks']['gamma']
        vega = option_chain['data']['data']['oc'][f'{int(strike)}.000000'][c_p]['greeks']['vega']
        volatility = option_chain['data']['data']['oc'][f'{int(strike)}.000000'][c_p]['implied_volatility']
        ltp = option_chain['data']['data']['oc'][f'{int(strike)}.000000'][c_p]['last_price']

        print(f'D:{delta}, T:{theta}, G:{gamma}, Vega:{vega}, Volatility:{round(volatility,2)}, LTP:{round(ltp,2)}')
        iv = volatility/100
        #iv = 21.60/100
        d1 = (math.log(spot / strike) + (risk_free_rate + (iv**2)/2) * time_to_expiry)/(iv*math.sqrt(time_to_expiry))
        '''===== delta = norm.cdf(d1) - 1. So, norm.cdf(d1)=delta+1    ======='''
        d2 = d1 - iv*math.sqrt(time_to_expiry)
        if c_p == 'ce' :
            price = spot*(norm.cdf(d1)) - strike*math.exp(-risk_free_rate*time_to_expiry)*norm.cdf(d2)
            price = price + theta *(1- vega/100)
        else :
            price = strike*math.exp(-risk_free_rate*time_to_expiry)*norm.cdf(-d2) - spot*norm.cdf(-d1)
            price = price - theta * (1 + vega/100)

        #print(f'{strike}: {round(price-theta,2)}, Theta= {theta}')
        return round(price,2)
    # End of opt_price()

    print(f'Spot Price : {nse_ltp}\n-------------------------------------')
    for key in atm_chain_dict.keys():
        secid = atm_chain_dict[key]['sec_id']
        strike = atm_chain_dict[key]['strike']
        c_p = atm_chain_dict[key]['call_put']
        price = opt_price(secid, strike, c_p, nse_ltp, day_diff/365)
        print(f'{key}: {price}')
    print("----------------------------------------")
    position_dict = position_kiki()
    if position_dict == {}:
        exit(0)
    for key in position_dict.keys():
        secid = position_dict[key]['sec_id']
        strike = position_dict[key]['strike']
        c_p = position_dict[key]['call_put']
        price = opt_price(secid, strike, c_p, nse_ltp, day_diff/365)
        print(f'{key}: {price}')


# End of ashol_func()

ashol_func()
