from django.shortcuts import render
from django.shortcuts import redirect
from django.http import FileResponse, HttpResponse, HttpResponseBadRequest, Http404
from django.urls import reverse
from django.template import loader
from django.conf import settings
from pathlib import Path
import os
import psycopg2
import subprocess
import sys
import datetime
from django.utils import timezone

# Create your views here.

SCRIPT_ROOT = Path(__file__).resolve().parent / "DB_Update_py"
CONFIG_PATH = Path(__file__).resolve().parent / "py-codes" / "config.py"
SCRIPT_TIMEOUT_SECONDS = 60 * 60
RUNNABLE_SCRIPTS = {
    "bulk_block_orders": {
        "title": "Bulk & Block Orders",
        "description": "Load NSE bulk and block order data into Postgres.",
        "filename": "Bulk_Block_Order_Postgres.py",
    },
    "indicators": {
        "title": "Indicators",
        "description": "Calculate and store stock indicators in Postgres.",
        "filename": "Indicators_Postgres.py",
    },
    "short_sell_orders": {
        "title": "Short Sell Orders",
        "description": "Load NSE short-selling order data into Postgres.",
        "filename": "Short_Sell_Orders_NSE_Postgres.py",
    },
    "stock_character": {
        "title": "Stock Character",
        "description": "Refresh stock character data in Postgres.",
        "filename": "Stock_Character_Postgres.py",
    },
    "long_term_data": {
        "title": "Long-Term Data",
        "description": "Refresh long-term stock data in Postgres.",
        "filename": "Stock_LongTermData_Postgres.py",
    },
    "price_levels": {
        "title": "Price Levels",
        "description": "Calculate and save stock price levels.",
        "filename": "Price_Levels_Postgres.py",
    },
    "pre_open": {
        "title": "Pre-Open NSE",
        "description": "Load the NSE pre-open market data.",
        "filename": "Pre_Open_NSE_Postgres.py",
    },
    "nifty_option_chain": {
        "title": "Nifty Option Chain",
        "description": "Refresh Nifty option-chain data in Postgres.",
        "filename": "Nifty_Option_Chain_Postgres.py",
    },
}


def config_status():
    """Return whether scripts must be blocked after a recent config change."""
    if not CONFIG_PATH.exists():
        return {"blocked": True, "reason": "config.py could not be found.", "modified": None}

    modified = datetime.datetime.fromtimestamp(CONFIG_PATH.stat().st_mtime, tz=datetime.timezone.utc)
    age = timezone.now() - modified
    blocked = age < datetime.timedelta(hours=24)
    return {
        "blocked": blocked,
        "reason": "config.py was modified less than 24 hours ago." if blocked else "config.py is older than 24 hours.",
        "modified": timezone.localtime(modified),
    }

def postgres_config():
    db = settings.DATABASES["postgres1"]
    return {
        "host": db["localhost"],
        "port": db["5432"],
        "database": db["postgres"],
        "user": db["postgres"],
        "password": db["Biman1@postgre"],
    }


def table_data(query):
    connection = psycopg2.connect(**postgres_config())
    try:
        with connection.cursor() as cursor:
            cursor.execute(query)
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
    finally:
        connection.close()

    return columns, [dict(zip(columns, row)) for row in rows]

def Trades(request):
    template = loader.get_template('GFS.html')
    return HttpResponse(template.render())

def main(request):
    template = loader.get_template('index.html')

    # Temporarily disable the original dashboard logic.
    # return render(
    #     request,
    #     "index.html",
    #     {
    #         "scripts": RUNNABLE_SCRIPTS,
    #         "config": config_status(),
    #         "result": None,
    #         "dashboard_url": reverse("trading_dashboard"),
    #     },
    # )

    # try:
    #     os.startfile(str(template_file))
    # except Exception:
    #     pass

    return HttpResponse(template.render())


# def run_script(request, script_key):
#     if request.method != "POST":
#         return HttpResponseBadRequest("Scripts must be started with POST.")

#     script = RUNNABLE_SCRIPTS.get(script_key)
#     if not script:
#         return HttpResponseBadRequest("Unknown script.")

#     config = config_status()
#     if config["blocked"]:
#         return render(request, "index.html", {
#             "scripts": RUNNABLE_SCRIPTS,
#             "config": config,
#             "result": {"success": False, "code": None, "message": config["reason"], "output": ""},
#             "dashboard_url": reverse("trading_dashboard"),
#         }, status=409)

#     script_path = SCRIPT_ROOT / script["filename"]
#     if not script_path.exists():
#         return HttpResponseBadRequest("Script file not found.")

#     try:
#         completed = subprocess.run(
#             [sys.executable, str(script_path)],
#             cwd=str(SCRIPT_ROOT),
#             capture_output=True,
#             text=True,
#             errors="replace",
#             timeout=SCRIPT_TIMEOUT_SECONDS,
#             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
#         )
#         output = (completed.stdout or "") + (completed.stderr or "")
#         result = {
#             "success": completed.returncode == 0,
#             "code": completed.returncode,
#             "message": "Completed successfully." if completed.returncode == 0 else "The script returned an error.",
#             "output": output[-12000:],
#             "title": script["title"],
#         }
#     except subprocess.TimeoutExpired as error:
#         output = error.stdout or ""
#         if isinstance(output, bytes):
#             output = output.decode("utf-8", errors="replace")
#         result = {"success": False, "code": None, "message": "The script exceeded the 60-minute limit.", "output": output[-12000:], "title": script["title"]}
#     except OSError as error:
#         result = {"success": False, "code": None, "message": f"Unable to start the script: {error}", "output": "", "title": script["title"]}

#     return render(request, "index.html", {
#         "scripts": RUNNABLE_SCRIPTS,
#         "config": config_status(),
#         "result": result,
#         "dashboard_url": reverse("trading_dashboard"),
#     })
  
def render_template_page(request, template_name):
    template = loader.get_template(template_name)
    return HttpResponse(template.render())


def btst_view(request):
    return render_template_page(request, 'BTST_Latest.html')


def dividend_stocks_view(request):
    return render_template_page(request, 'Dividend_Stocks.html')


def gfs_postgres_view(request):
    return render_template_page(request, 'GFS_Postgres_report.html')


def intraday_indicators_view(request):
    return render_template_page(request, 'Intraday_Indicators.html')


def stock_fundamentals_view(request):
    return render_template_page(request, 'Stock_Fundamentals.html')


def stock_character_view(request):
    return render_template_page(request, 'Stock_Character.html')


def trading_dashboard_view(request):
    return render_template_page(request, 'Trading_Dashboard.html')


def stock_longterm_view(request):
    columns, data = table_data("SELECT * FROM stock_longterm ORDER BY symbol")

    return render(
        request,
        "Stock_Longterm_Copilot.html",
        {
            "columns": columns,
            "data": data
        }
    )


def stock_indicators_view(request):
    columns, data = table_data("SELECT * FROM stock_indicators ORDER BY symbol")

    return render(
        request,
        "show_table.html",
        {
            "table_title": "Stock Indicators",
            "columns": columns,
            "data": data,
        },
    )
    


def trading_dashboard(request):
    """Serve the standalone dashboard generated by dashboard_HTML.py."""
    # dashboard_path = Path(__file__).resolve().parent / "templates" / "Trading_Dashboard.html"
    # dashboard_path = 'D:/Trade/Algo-Trade/Django-app/trade_venv1/Biman_Trades/Trades/templates/trading_dashboard.html'
    template = loader.get_template('trading_dashboard.html')
    return HttpResponse(template.render())

    # if not dashboard_path.exists():
    #     raise Http404("Trading dashboard HTML was not found. Run dashboard_HTML.py first.")

    # return FileResponse(dashboard_path.open("rb"), content_type="text/html; charset=utf-8")

    
