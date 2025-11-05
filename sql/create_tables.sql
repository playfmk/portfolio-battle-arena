-- Portfolio Battle Arena - Delta Table Setup
-- These tables store real-time trading simulation data

-- Create catalog and schema if they don't exist
-- CREATE CATALOG IF NOT EXISTS fintech_demo;
-- CREATE SCHEMA IF NOT EXISTS fintech_demo.portfolio;

USE fintech_demo.portfolio;

-- ============================================================================
-- User Trades Table
-- High-velocity table for streaming trade submissions
-- ============================================================================
CREATE TABLE IF NOT EXISTS fintech_demo.portfolio.user_trades (
    trade_id STRING COMMENT 'Unique trade identifier',
    username STRING COMMENT 'User who submitted the trade',
    symbol STRING COMMENT 'Stock ticker symbol',
    action STRING COMMENT 'BUY or SELL',
    quantity INT COMMENT 'Number of shares',
    entry_price DOUBLE COMMENT 'Price per share',
    total_value DOUBLE COMMENT 'Total trade value (quantity * price)',
    timestamp STRING COMMENT 'Trade submission timestamp',
    batch_id STRING COMMENT 'Batch identifier for grouping',
    writer_type STRING COMMENT 'Writer used (zerobus, direct_delta, mock)'
) 
USING DELTA
COMMENT 'User-submitted trades streamed via Zerobus'
TBLPROPERTIES (
    'delta.enableChangeDataFeed' = 'true',
    'delta.autoOptimize.optimizeWrite' = 'true',
    'delta.autoOptimize.autoCompact' = 'true'
);

-- ============================================================================
-- Portfolio Snapshots Table
-- Aggregated portfolio performance over time
-- ============================================================================
CREATE TABLE IF NOT EXISTS fintech_demo.portfolio.portfolio_snapshots (
    snapshot_id STRING COMMENT 'Unique snapshot identifier',
    username STRING COMMENT 'Portfolio owner',
    total_value DOUBLE COMMENT 'Total portfolio value',
    total_pnl DOUBLE COMMENT 'Total profit/loss',
    pnl_pct DOUBLE COMMENT 'P&L percentage',
    num_positions INT COMMENT 'Number of open positions',
    top_holding STRING COMMENT 'Largest position by value',
    snapshot_time STRING COMMENT 'Snapshot timestamp'
)
USING DELTA
COMMENT 'Real-time portfolio performance snapshots';

-- ============================================================================
-- Sentiment Votes Table
-- User sentiment data for stocks (high velocity)
-- ============================================================================
CREATE TABLE IF NOT EXISTS fintech_demo.portfolio.sentiment_votes (
    vote_id STRING COMMENT 'Unique vote identifier',
    username STRING COMMENT 'User who voted',
    symbol STRING COMMENT 'Stock ticker symbol',
    sentiment STRING COMMENT 'BULLISH, BEARISH, or NEUTRAL',
    confidence INT COMMENT 'Confidence level (1-10)',
    timestamp STRING COMMENT 'Vote timestamp',
    batch_id STRING COMMENT 'Batch identifier'
)
USING DELTA
COMMENT 'Community sentiment votes on stocks'
TBLPROPERTIES (
    'delta.enableChangeDataFeed' = 'true'
);

-- ============================================================================
-- Leaderboard Materialized View (Optional)
-- Pre-aggregated leaderboard for fast queries
-- ============================================================================
CREATE OR REPLACE VIEW fintech_demo.portfolio.leaderboard_view AS
SELECT 
    username,
    COUNT(*) as total_trades,
    SUM(CASE WHEN action = 'BUY' THEN total_value ELSE -total_value END) as net_investment,
    COUNT(DISTINCT symbol) as unique_symbols,
    MAX(timestamp) as last_trade_time
FROM fintech_demo.portfolio.user_trades
GROUP BY username
ORDER BY total_trades DESC, net_investment DESC;

-- ============================================================================
-- Grant Permissions (Update with your service principal name)
-- ============================================================================

-- Example: Grant permissions to a service principal
-- GRANT USE_CATALOG ON CATALOG fintech_demo TO `portfolio-service-principal`;
-- GRANT USE_SCHEMA ON SCHEMA fintech_demo.portfolio TO `portfolio-service-principal`;
-- GRANT SELECT, MODIFY ON TABLE fintech_demo.portfolio.user_trades TO `portfolio-service-principal`;
-- GRANT SELECT, MODIFY ON TABLE fintech_demo.portfolio.portfolio_snapshots TO `portfolio-service-principal`;
-- GRANT SELECT, MODIFY ON TABLE fintech_demo.portfolio.sentiment_votes TO `portfolio-service-principal`;

-- ============================================================================
-- Verification Queries
-- ============================================================================

-- Check table exists
SHOW TABLES IN fintech_demo.portfolio;

-- View recent trades
SELECT * FROM fintech_demo.portfolio.user_trades ORDER BY timestamp DESC LIMIT 10;

-- Check leaderboard
SELECT * FROM fintech_demo.portfolio.leaderboard_view LIMIT 10;

-- Performance stats
SELECT 
    writer_type,
    COUNT(*) as trade_count,
    COUNT(DISTINCT username) as unique_users,
    SUM(total_value) as total_volume
FROM fintech_demo.portfolio.user_trades
GROUP BY writer_type;
