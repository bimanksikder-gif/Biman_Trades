-- SQL Script to Create STOCK_LONGTERM Table
-- This table stores long-term technical indicators calculated from 365 days of historical data

CREATE TABLE IF NOT EXISTS stock_longterm (
    symbol VARCHAR(20) PRIMARY KEY,
    nse_index VARCHAR(50),
    tag1 VARCHAR(50),
    industry VARCHAR(100),
    sector VARCHAR(100),

    -- Daily Indicators (1-day timeframe)
    daily_rsi_14 DECIMAL(5, 2),           -- RSI with 14 period
    daily_ema_100 DECIMAL(10, 2),         -- EMA with 100 days
    daily_ema_200 DECIMAL(10, 2),         -- EMA with 200 days

    -- Weekly Indicators (Weekly timeframe aggregated from daily data)
    weekly_rsi_14 DECIMAL(5, 2),          -- RSI with 14 period
    weekly_ema_5 DECIMAL(10, 2),          -- EMA with 5 periods
    weekly_ema_21 DECIMAL(10, 2),         -- EMA with 21 periods
    weekly_bb_high DECIMAL(10, 2),        -- Bollinger Bands High (21 period)
    weekly_bb_mid DECIMAL(10, 2),         -- Bollinger Bands Mid (21 period)
    weekly_bb_low DECIMAL(10, 2),         -- Bollinger Bands Low (21 period)
    weekly_volume DECIMAL(15, 2),         -- Total volume for the week
    weekly_volume_ema_5 DECIMAL(15, 2),   -- Volume EMA with 5 periods

    -- Monthly Indicators (Monthly timeframe aggregated from daily data)
    monthly_rsi_14 DECIMAL(5, 2),         -- RSI with 14 period
    monthly_ema_5 DECIMAL(10, 2),         -- EMA with 5 periods
    monthly_volume DECIMAL(15, 2),        -- Total volume for the month
    monthly_volume_ema_5 DECIMAL(15, 2),  -- Volume EMA with 5 periods

    -- Additional Fields
    last_price DECIMAL(10, 2),            -- Last closing price
    last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index for better query performance
CREATE INDEX IF NOT EXISTS idx_stock_longterm_nse_index ON stock_longterm(nse_index);
CREATE INDEX IF NOT EXISTS idx_stock_longterm_tag1 ON stock_longterm(tag1);
CREATE INDEX IF NOT EXISTS idx_stock_longterm_sector ON stock_longterm(sector);

