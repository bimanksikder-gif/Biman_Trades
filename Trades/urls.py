from django.urls import path
from . import views

urlpatterns = [
    path('', views.main, name='main'),
    path('Trades', views.Trades, name='Trades'),
    path("stock_longterm_view", views.stock_longterm_view, name="stock_longterm_view"),
    path("stock_indicators_view", views.stock_indicators_view, name="stock_indicators_view"),
    path("gfs_postgres_view", views.gfs_postgres_view, name="gfs_postgres_view"),
    path("trading-dashboard/", views.trading_dashboard, name="trading_dashboard"),
    path("run_script/<str:script_key>", views.run_script, name="run_script"),
]
