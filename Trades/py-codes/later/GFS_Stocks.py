import time
import config
import dhanhq
from dhanhq import DhanContext

'''
GFS : Grandfather Father Son
Grandfather Monthly RSI>60
Father Weekly RSI>60
Son Daily RSI>40 but below 60 and any reversal pattern for uptrend; daily_close>previous_close
'''

from dhanhq import DhanContext
from dhanhq import dhanhq
import pandas as pd
import talib
from datetime import datetime, timedelta
from Stock_List import *
import os
import webbrowser

# ==========================================
# CONFIGURATION
# ==========================================

CLIENT_ID = config.Biman.DHAN_CLIENT_ID
ACCESS_TOKEN = config.Biman.DHAN_ACCESS_TOKEN

ctx = DhanContext(CLIENT_ID, ACCESS_TOKEN)
dhan = dhanhq(ctx)

# NSE Stocks Security IDs
# stocks = {
#     "RELIANCE": "2885",
#     "TCS": "11536",
#     "INFY": "1594",
#     "HDFCBANK": "1333",
#     "ICICIBANK": "4963"
# }


def generate_html_report(result_df):

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    py_file_name = os.path.abspath(__file__)

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>GFS</title>

        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 20px;
                background-color: #f4f4f4;
            }}

            h1 {{
                color: #333;
            }}

            .summary {{
                margin-bottom: 20px;
                font-size: 16px;
            }}

            table {{
                border-collapse: collapse;
                width: 100%;
                background-color: white;
            }}

            th {{
                background-color: #2c3e50;
                color: white;
                cursor: pointer;
                padding: 10px;
            }}

            td {{
                border: 1px solid #ddd;
                padding: 8px;
                text-align: center;
            }}

            tr:nth-child(even) {{
                background-color: #f2f2f2;
            }}

            tr:hover {{
                background-color: #ddd;
            }}

            .pass {{
                color: green;
                font-weight: bold;
            }}
        </style>

        <script>
        function sortTable(n) {{

            var table, rows, switching, i, x, y, shouldSwitch, dir, switchcount = 0;

            table = document.getElementById("scannerTable");
            switching = true;
            dir = "desc";

            while (switching) {{
                switching = false;
                rows = table.rows;

                for (i = 1; i < (rows.length - 1); i++) {{

                    shouldSwitch = false;

                    x = rows[i].getElementsByTagName("TD")[n];
                    y = rows[i + 1].getElementsByTagName("TD")[n];

                    if (dir == "asc") {{
                        if (parseFloat(x.innerHTML) > parseFloat(y.innerHTML)) {{
                            shouldSwitch = true;
                            break;
                        }}
                    }}
                    else {{
                        if (parseFloat(x.innerHTML) < parseFloat(y.innerHTML)) {{
                            shouldSwitch = true;
                            break;
                        }}
                    }}
                }}

                if (shouldSwitch) {{
                    rows[i].parentNode.insertBefore(rows[i + 1], rows[i]);
                    switching = true;
                    switchcount++;
                }}
                else {{
                    if (switchcount == 0 && dir == "desc") {{
                        dir = "asc";
                        switching = true;
                    }}
                }}
            }}
        }}
        </script>

    </head>

    <body>

        <h1>GFS: Grandfather, Father, Son ; RSI Multi-Timeframe Scanner</h1>

        <div class="summary">
            Executed PY : {py_file_name}<br><br>
            Generated: {timestamp}<br>
            Stocks Found: {len(result_df)}
        </div>

        <table id="scannerTable">

            <tr>
                <th onclick="sortTable(0)">Symbol</th>
                <th onclick="sortTable(1)">Monthly RSI</th>
                <th onclick="sortTable(2)">Weekly RSI</th>
                <th onclick="sortTable(3)">Daily RSI</th>
                <th onclick="sortTable(4)">Close</th>
                <th onclick="sortTable(5)">Prev Body</th>
                <th onclick="sortTable(6)">Daily ATR</th>
            </tr>
    """

    for _, row in result_df.iterrows():

        html += f"""
        <tr>
            <td>{row['Symbol']}</td>
            <td>{row['Monthly RSI']}</td>
            <td>{row['Weekly RSI']}</td>
            <td>{row['Daily RSI']}</td>
            <td>{row['Close']}</td>
            <td>{row['Prev Close']}</td>
            <td>{row['Daily ATR']}</td>
        </tr>
        """

    html += """
        </table>

    </body>
    </html>
    """

    html_file = "D:/Trade/Algo-Trade/Django-app/trade_venv1/Biman_Trades/Trades/templates/GFS.html"
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html)

    print("HTML report generated: rsi_scanner_report.html")
    chrome_path = "C:/Program Files/Google/Chrome/Application/chrome.exe %s"
    webbrowser.get(chrome_path).open(html_file)


# ==========================================
# GET DAILY DATA
# ==========================================

FROM_DATE = "2023-01-01"
TO_DATE = datetime.now().strftime("%Y-%m-%d")
BACK_3day = (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d")

def get_daily_data(security_id):
    i = 0
    while i < 4 :
        response = dhan.historical_daily_data(
            security_id=security_id,
            exchange_segment="NSE_EQ",
            instrument_type="EQUITY",
            from_date=FROM_DATE,
            to_date=TO_DATE
        )
        if response.get('status') == 'success':
            print(".",end="")
            break
        else :
            # print(response.get('remarks'))
            print(symbol, "!, ", end="")
            i = i+1
            time.sleep(0.5)

    df = pd.DataFrame({
        "timestamp": response["data"]["timestamp"],
        "open": response["data"]["open"],
        "high": response["data"]["high"],
        "low": response["data"]["low"],
        "close": response["data"]["close"],
        "volume": response["data"]["volume"]
    })

    df["date"] = pd.to_datetime(df["timestamp"], unit="s")
    df.set_index("date", inplace=True)

    return df


# ==========================================
# RSI CALCULATION
# ==========================================

def calculate_rsi(close_series):
    return talib.RSI(close_series.values.astype(float), timeperiod=14)


# ==========================================
# SCANNER
# ==========================================

qualified = []

stocks = NIFTY_250_Dhan

for symbol, security_id in stocks.items():
    try:
        df = get_daily_data(security_id)

        if len(df) < 250:
            continue

        # Daily RSI
        df["daily_rsi"] = calculate_rsi(df["close"])
        daily_rsi = df["daily_rsi"].iloc[-1]

        # Weekly Data
        weekly = df.resample("W-FRI").agg({
            "open": "first",
            "high": "max",
            "low": "min",
            "close": "last",
            "volume": "sum"
        })

        weekly["rsi"] = calculate_rsi(weekly["close"])
        weekly_rsi = weekly["rsi"].iloc[-1]

        # Monthly Data
        monthly = df.resample("ME").agg({
            "open": "first",
            "high": "max",
            "low": "min",
            "close": "last",
            "volume": "sum"
        })

        monthly["rsi"] = calculate_rsi(monthly["close"])
        monthly_rsi = monthly["rsi"].iloc[-1]

        current_close = df["close"].iloc[-1]
        prev_close = max(df["close"].iloc[-2], df["open"].iloc[-2])
        l_atr = 0

        df["vol_ema"] = talib.EMA(df["volume"].to_numpy(dtype=float), timeperiod=14)
        latest_7_days = df.tail(7)
        has_volume_above_ema = (latest_7_days["volume"] > latest_7_days["vol_ema"]).any()

        if (monthly_rsi > 60 and weekly_rsi > 60 and 40 < daily_rsi < 50) :
            while True:
                intra_data = dhan.intraday_minute_data(security_id, "NSE_EQ", "EQUITY", BACK_3day,
                                                              TO_DATE, 15)
                if intra_data.get('status') == 'success':
                    print(symbol)
                    break
                else:
                    time.sleep(0.5)
                    # print("Intraday", symbol, ": ", intra_data.get('remarks'))
                    print("#",end="")

            if intra_data['data']['close'] :
                prev_close = max(df["close"].iloc[-1], df["open"].iloc[-1])
                current_close = intra_data['data']['close'][-1]
                atr = talib.ATR(df["high"].to_numpy(), df["low"].to_numpy(), df["close"].to_numpy(), timeperiod=14)
                l_atr = round(atr[-1], 2)

            
            if has_volume_above_ema:
                qualified.append({
                "Symbol": symbol,
                "Monthly RSI": round(monthly_rsi, 2),
                "Weekly RSI": round(weekly_rsi, 2),
                "Daily RSI": round(daily_rsi, 2),
                "Close": round(current_close, 2),
                "Prev Close": round(prev_close, 2),
                "Daily ATR": round(l_atr),
            })

    except Exception as e:
        print(f"{symbol}: {e}")

# ==========================================
# OUTPUT
# ==========================================

result_df = pd.DataFrame(qualified)
print("Analysis done")

if len(result_df):
    print("\nStocks Matching Setup\n")
    print(result_df.sort_values("Daily RSI"))
    generate_html_report(result_df)
else:
    print("No stocks found.")
