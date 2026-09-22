from django.urls import path
from . import views

urlpatterns = [
    path('', views.main, name='main'),
    path('Trades', views.Trades, name='Trades'),
    path('BTST_Latest.html/', views.btst_view, name='btst'),
    path('Dividend_Stocks.html', views.dividend_stocks_view, name='dividend_stocks'),
    path('Intraday_Indicators.html/', views.intraday_indicators_view, name='intraday_indicators'),
    path('GFS_Postgres_report.html/', views.gfs_postgres_view, name='gfs_postgres_report'),
    path('Stock_Fundamentals.html/', views.stock_fundamentals_view, name='stock_fundamentals'),
    path('Stock_Character.html/', views.stock_character_view, name='stock_character'),
    path('Trading_Dashboard.html/', views.trading_dashboard_view, name='trading_dashboard'),
    path("stock_longterm_view", views.stock_longterm_view, name="stock_longterm_view"),
    path("stock_indicators_view", views.stock_indicators_view, name="stock_indicators_view"),
    # path("run_script/<str:script_key>", views.run_script, name="run_script"),
]
