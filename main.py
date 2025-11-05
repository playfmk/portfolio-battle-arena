"""
Portfolio Battle Arena - Interactive Trading Simulation
Powered by Databricks Zerobus for high-velocity trade streaming
"""
import os
import uuid
import logging
from datetime import datetime
from typing import List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, validator

from writers.factory import create_writer
from writers.interface import DataWriterInterface

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

CATALOG = os.getenv("DATABRICKS_CATALOG", "fintech_demo")
SCHEMA = os.getenv("DATABRICKS_SCHEMA", "portfolio")
TRADES_TABLE = f"{CATALOG}.{SCHEMA}.user_trades"
PORTFOLIO_TABLE = f"{CATALOG}.{SCHEMA}.portfolio_snapshots"
SENTIMENT_TABLE = f"{CATALOG}.{SCHEMA}.sentiment_votes"

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events"""
    logger.info("=" * 80)
    logger.info("🏦 PORTFOLIO BATTLE ARENA STARTING")
    logger.info("=" * 80)
    logger.info(f"📊 Target Tables:")
    logger.info(f"   - Trades: {TRADES_TABLE}")
    logger.info(f"   - Portfolios: {PORTFOLIO_TABLE}")
    logger.info(f"   - Sentiment: {SENTIMENT_TABLE}")
    
    zerobus_enabled = os.getenv("ENABLE_ZEROBUS_WRITER", "true").lower() == "true"
    direct_enabled = os.getenv("ENABLE_DIRECT_DELTA_WRITER", "true").lower() == "true"
    
    logger.info(f"🔧 Writer Configuration:")
    logger.info(f"   - Zerobus Writer: {'✅ ENABLED' if zerobus_enabled else '❌ DISABLED'}")
    logger.info(f"   - Direct Delta Writer: {'✅ ENABLED' if direct_enabled else '❌ DISABLED'}")
    logger.info("=" * 80)
    
    yield
    
    logger.info("🛑 Portfolio Battle Arena shutting down")

app = FastAPI(
    title="Portfolio Battle Arena",
    description="Real-time trading simulation powered by Databricks Zerobus",
    version="1.0.0",
    lifespan=lifespan
)

class TradeSubmission(BaseModel):
    """User-submitted trade data"""
    username: str
    symbol: str
    action: str
    quantity: int
    entry_price: float
    writer_type: str = "zerobus"
    
    @validator('symbol')
    def symbol_uppercase(cls, v):
        return v.upper().strip()
    
    @validator('action')
    def action_valid(cls, v):
        if v.upper() not in ['BUY', 'SELL']:
            raise ValueError('Action must be BUY or SELL')
        return v.upper()
    
    @validator('quantity')
    def quantity_positive(cls, v):
        if v <= 0:
            raise ValueError('Quantity must be positive')
        return v
    
    @validator('entry_price')
    def price_positive(cls, v):
        if v <= 0:
            raise ValueError('Price must be positive')
        return v
    
    @validator('writer_type')
    def writer_type_valid(cls, v):
        if v.lower() not in ['zerobus', 'direct_delta', 'mock']:
            raise ValueError('Writer type must be zerobus, direct_delta, or mock')
        return v.lower()

class SentimentVote(BaseModel):
    """User sentiment vote on a stock"""
    username: str
    symbol: str
    sentiment: str
    confidence: int
    
    @validator('symbol')
    def symbol_uppercase(cls, v):
        return v.upper().strip()
    
    @validator('sentiment')
    def sentiment_valid(cls, v):
        if v.upper() not in ['BULLISH', 'BEARISH', 'NEUTRAL']:
            raise ValueError('Sentiment must be BULLISH, BEARISH, or NEUTRAL')
        return v.upper()
    
    @validator('confidence')
    def confidence_range(cls, v):
        if not 1 <= v <= 10:
            raise ValueError('Confidence must be between 1 and 10')
        return v

class TradeRequest(BaseModel):
    """API request format for trade submissions"""
    trades: List[TradeSubmission]

class SentimentRequest(BaseModel):
    """API request format for sentiment votes"""
    votes: List[SentimentVote]

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main web interface"""
    try:
        with open("static/index.html", "r") as f:
            return f.read()
    except FileNotFoundError:
        return HTMLResponse(
            content="<h1>Portfolio Battle Arena</h1><p>UI not found. See /docs for API.</p>",
            status_code=200
        )

@app.post("/api/v1/submit-trade")
async def submit_trade(request: TradeRequest):
    """
    Submit trades to Delta Lake via Zerobus or Direct Delta writer
    
    This endpoint demonstrates high-velocity streaming of financial data
    """
    batch_id = str(uuid.uuid4())[:8]
    timestamp = datetime.utcnow().isoformat()
    
    logger.info("=" * 80)
    logger.info(f"🚀 NEW TRADE BATCH - ID: {batch_id}")
    logger.info(f"📊 Batch Details:")
    logger.info(f"   - Number of Trades: {len(request.trades)}")
    logger.info(f"   - Timestamp: {timestamp}")
    
    if not request.trades:
        raise HTTPException(status_code=400, detail="No trades provided")
    
    writer_type = request.trades[0].writer_type
    logger.info(f"   - Writer Type: {writer_type.upper()}")
    logger.info("=" * 80)
    
    try:
        writer = create_writer(writer_type)
        
        trade_records = []
        for idx, trade in enumerate(request.trades, 1):
            trade_id = str(uuid.uuid4())
            total_value = trade.quantity * trade.entry_price
            
            record = {
                "trade_id": trade_id,
                "username": trade.username,
                "symbol": trade.symbol,
                "action": trade.action,
                "quantity": trade.quantity,
                "entry_price": trade.entry_price,
                "total_value": total_value,
                "timestamp": timestamp,
                "batch_id": batch_id,
                "writer_type": writer_type
            }
            trade_records.append(record)
            
            logger.info(f"📝 Trade {idx}: {trade.username} - {trade.action} {trade.quantity} {trade.symbol} @ ${trade.entry_price:.2f}")
        
        start_time = datetime.utcnow()
        await writer.write_data(trade_records, TRADES_TABLE)
        processing_time_ms = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        throughput = len(trade_records) / (processing_time_ms / 1000) if processing_time_ms > 0 else 0
        
        logger.info("=" * 80)
        logger.info(f"✅ BATCH COMPLETE - ID: {batch_id}")
        logger.info(f"⚡ Performance Metrics:")
        logger.info(f"   - Processing Time: {processing_time_ms:.2f}ms")
        logger.info(f"   - Throughput: {throughput:.2f} trades/second")
        logger.info(f"   - Writer: {writer_type.upper()}")
        logger.info("=" * 80)
        
        return {
            "status": "success",
            "message": f"Successfully streamed {len(trade_records)} trade(s) via {writer_type}",
            "batch_id": batch_id,
            "trades_count": len(trade_records),
            "writer_type": writer_type,
            "table": TRADES_TABLE,
            "performance": {
                "processing_time_ms": round(processing_time_ms, 2),
                "throughput_per_sec": round(throughput, 2)
            },
            "trades": [
                {
                    "trade_id": r["trade_id"],
                    "username": r["username"],
                    "symbol": r["symbol"],
                    "action": r["action"],
                    "quantity": r["quantity"],
                    "entry_price": r["entry_price"],
                    "total_value": r["total_value"]
                }
                for r in trade_records
            ]
        }
        
    except Exception as e:
        logger.error(f"❌ ERROR processing trades: {str(e)}")
        logger.exception(e)
        raise HTTPException(status_code=500, detail=f"Error processing trades: {str(e)}")

@app.post("/api/v1/submit-sentiment")
async def submit_sentiment(request: SentimentRequest):
    """
    Submit sentiment votes to Delta Lake
    
    Demonstrates high-velocity streaming of user sentiment data
    """
    batch_id = str(uuid.uuid4())[:8]
    timestamp = datetime.utcnow().isoformat()
    
    logger.info(f"📊 Sentiment Batch {batch_id}: {len(request.votes)} votes")
    
    try:
        writer_type = "zerobus"
        writer = create_writer(writer_type)
        
        vote_records = []
        for vote in request.votes:
            vote_id = str(uuid.uuid4())
            record = {
                "vote_id": vote_id,
                "username": vote.username,
                "symbol": vote.symbol,
                "sentiment": vote.sentiment,
                "confidence": vote.confidence,
                "timestamp": timestamp,
                "batch_id": batch_id
            }
            vote_records.append(record)
        
        await writer.write_data(vote_records, SENTIMENT_TABLE)
        
        return {
            "status": "success",
            "message": f"Streamed {len(vote_records)} sentiment vote(s)",
            "batch_id": batch_id,
            "votes_count": len(vote_records)
        }
        
    except Exception as e:
        logger.error(f"Error processing sentiment votes: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/leaderboard")
async def get_leaderboard():
    """
    Get current leaderboard standings
    
    In production, this would query aggregated Delta tables
    """
    return {
        "status": "success",
        "leaderboard": [
            {"rank": 1, "username": "Sarah_Trader", "pnl_pct": 15.2, "trades": 50},
            {"rank": 2, "username": "Mike_Bull", "pnl_pct": 12.8, "trades": 32},
            {"rank": 3, "username": "Alex_Invest", "pnl_pct": 8.5, "trades": 15},
        ],
        "note": "This is mock data. Connect to Delta table for real rankings."
    }

@app.get("/debug/writer-status")
async def writer_status():
    """Check availability of different writers"""
    zerobus_enabled = os.getenv("ENABLE_ZEROBUS_WRITER", "true").lower() == "true"
    direct_enabled = os.getenv("ENABLE_DIRECT_DELTA_WRITER", "true").lower() == "true"
    
    return {
        "zerobus_writer": {
            "enabled": zerobus_enabled,
            "available": zerobus_enabled
        },
        "direct_delta_writer": {
            "enabled": direct_enabled,
            "available": direct_enabled
        },
        "mock_writer": {
            "enabled": True,
            "available": True
        }
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "app": "portfolio-battle-arena", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
