# 🏦 Portfolio Battle Arena

**Real-time trading simulation powered by Databricks Zerobus**

An interactive web application that demonstrates high-velocity financial data streaming using Databricks Zerobus. Users compete by submitting trades, building portfolios, and climbing the leaderboard in real-time.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Databricks](https://img.shields.io/badge/databricks-apps-red)
![FastAPI](https://img.shields.io/badge/fastapi-0.104-green)

---

## 🎯 Overview

Portfolio Battle Arena is a **fintech-focused interactive demo** that showcases:

- ✅ **User-driven data submission** - Users submit trades like adding products
- ✅ **High-velocity streaming** - Zerobus handles thousands of trades per second
- ✅ **Real-time leaderboards** - Compete with other traders globally
- ✅ **Multiple writer patterns** - Compare Zerobus vs Direct Delta performance
- ✅ **Educational gaming** - Learn portfolio management through simulation

### Key Differentiators

| Feature | Traditional Demo | Portfolio Battle Arena |
|---------|-----------------|------------------------|
| **Data Type** | Product catalog | Financial trades |
| **User Engagement** | Single submission | Ongoing portfolio building |
| **Competition** | None | Live leaderboards & rankings |
| **Real-time Updates** | Static | Dynamic market prices |
| **Educational Value** | Basic concepts | Fintech & trading principles |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│           Web Interface                  │
│  ┌────────────┐      ┌────────────┐    │
│  │ Trade Form │      │ Leaderboard│    │
│  │  - Symbol  │      │  Rankings  │    │
│  │  - Action  │      │  P&L Stats │    │
│  │  - Quantity│      │            │    │
│  └────────────┘      └────────────┘    │
└────────────┬────────────────────────────┘
             │ REST API
┌────────────▼────────────────────────────┐
│         FastAPI Backend                  │
│  ┌──────────────────────────────────┐  │
│  │  Writer Factory (Dynamic)        │  │
│  │  ├─ Zerobus Writer (⚡ Fast)     │  │
│  │  ├─ Direct Delta Writer (🎯)    │  │
│  │  └─ Mock Writer (🧪 Testing)    │  │
│  └──────────────────────────────────┘  │
└────────────┬────────────────────────────┘
             │ Zerobus Direct Write
┌────────────▼────────────────────────────┐
│        Delta Tables (Unity Catalog)      │
│  ┌────────────────────────────────────┐ │
│  │ user_trades (high velocity)        │ │
│  │ portfolio_snapshots                │ │
│  │ sentiment_votes                    │ │
│  │ leaderboard_aggregates             │ │
│  └────────────────────────────────────┘ │
└──────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Databricks workspace with Unity Catalog enabled
- Databricks CLI configured
- Service Principal with appropriate permissions

### Local Development

1. **Clone and navigate**:
   ```bash
   cd portfolio-battle-arena
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run locally**:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

4. **Open browser**:
   - Web UI: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Databricks Deployment

1. **Setup Delta tables**:
   ```sql
   -- Run sql/create_tables.sql in Databricks SQL
   ```

2. **Configure credentials** in `app.yaml`:
   ```yaml
   env:
     - name: DATABRICKS_CLIENT_ID
       value: your-client-id
     - name: DATABRICKS_CLIENT_SECRET
       value: your-client-secret
   ```

3. **Deploy**:
   ```bash
   databricks apps deploy portfolio-battle-arena
   ```

---

## 📊 User Experience

### Submitting a Trade

1. **Enter your username** (e.g., "CryptoKing")
2. **Fill in trade details**:
   - Stock symbol: `AAPL`
   - Action: `BUY` or `SELL`
   - Quantity: `100`
   - Entry price: `$175.50`
3. **Choose writer type**:
   - ⚡ **Zerobus** - High-speed streaming (18-25ms)
   - 🎯 **Direct Delta** - Reliable SQL-based (100-150ms)
   - 🧪 **Mock** - Testing without persistence
4. **Click "Stream Trade to Delta"**
5. **View instant results**:
   - Processing time
   - Throughput metrics
   - Trade confirmation
   - Updated portfolio value

### Sample Response

```json
{
  "status": "success",
  "message": "Successfully streamed 1 trade(s) via zerobus",
  "batch_id": "a7f3d2e1",
  "trades_count": 1,
  "writer_type": "zerobus",
  "performance": {
    "processing_time_ms": 23.45,
    "throughput_per_sec": 42.67
  },
  "trades": [{
    "trade_id": "550e8400-e29b-41d4-a716-446655440000",
    "username": "CryptoKing",
    "symbol": "AAPL",
    "action": "BUY",
    "quantity": 100,
    "entry_price": 175.50,
    "total_value": 17550.00
  }]
}
```

---

## 🎮 Features

### 1. Trade Submission
- **User-driven data input** like the original product demo
- **Real-time validation** of stock symbols and prices
- **Batch processing** for multiple simultaneous trades
- **Performance metrics** displayed instantly

### 2. Writer System
- **Modular architecture** following factory pattern
- **Dynamic selection** - choose writer at submission time
- **Fallback mechanism** - automatic failover to Mock writer
- **Performance comparison** - see speed differences live

### 3. Live Leaderboard
- **Rankings** by portfolio performance
- **Stats** showing trade count, P&L percentage
- **Real-time updates** as new trades stream in
- **Competitive gaming** element drives engagement

### 4. Sentiment Voting (Coming Soon)
- Vote BULLISH/BEARISH on stocks
- Community sentiment aggregation
- Confidence scoring (1-10)
- High-velocity sentiment streaming

---

## 🗃️ Delta Tables

### user_trades
High-velocity table for trade submissions:
```sql
CREATE TABLE fintech_demo.portfolio.user_trades (
    trade_id STRING,
    username STRING,
    symbol STRING,
    action STRING,
    quantity INT,
    entry_price DOUBLE,
    total_value DOUBLE,
    timestamp STRING,
    batch_id STRING,
    writer_type STRING
);
```

### portfolio_snapshots
Aggregated portfolio performance:
```sql
CREATE TABLE fintech_demo.portfolio.portfolio_snapshots (
    snapshot_id STRING,
    username STRING,
    total_value DOUBLE,
    total_pnl DOUBLE,
    pnl_pct DOUBLE,
    num_positions INT,
    top_holding STRING,
    snapshot_time STRING
);
```

### sentiment_votes
Community sentiment data:
```sql
CREATE TABLE fintech_demo.portfolio.sentiment_votes (
    vote_id STRING,
    username STRING,
    symbol STRING,
    sentiment STRING,
    confidence INT,
    timestamp STRING,
    batch_id STRING
);
```

---

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABRICKS_CATALOG` | Unity Catalog name | `fintech_demo` |
| `DATABRICKS_SCHEMA` | Schema name | `portfolio` |
| `ENABLE_ZEROBUS_WRITER` | Enable Zerobus writer | `true` |
| `ENABLE_DIRECT_DELTA_WRITER` | Enable Direct Delta writer | `true` |
| `DATABRICKS_CLIENT_ID` | Service Principal ID | - |
| `DATABRICKS_CLIENT_SECRET` | Service Principal secret | - |
| `DATABRICKS_WAREHOUSE_ID` | SQL warehouse ID | - |

---

## 📡 API Endpoints

### Submit Trade
```http
POST /api/v1/submit-trade
Content-Type: application/json

{
  "trades": [{
    "username": "Alex_Trader",
    "symbol": "TSLA",
    "action": "BUY",
    "quantity": 50,
    "entry_price": 210.50,
    "writer_type": "zerobus"
  }]
}
```

### Get Leaderboard
```http
GET /api/v1/leaderboard
```

### Health Check
```http
GET /health
```

### Writer Status
```http
GET /debug/writer-status
```

---

## 🎯 Use Cases

### 1. Demo & Education
- **Showcase Zerobus** capabilities to customers
- **Teach fintech concepts** through interactive simulation
- **Compare ingestion patterns** (batch vs streaming)

### 2. Proof of Concept
- **Test high-velocity scenarios** before production
- **Validate writer performance** under load
- **Prototype portfolio systems** quickly

### 3. Competitive Events
- **Host trading competitions** at conferences
- **Hackathon challenges** with real-time leaderboards
- **Customer engagement** through gamification

---

## 🚀 Future Enhancements

### Phase 2: Real Market Data
- [ ] Integrate live stock prices (Alpha Vantage, Polygon.io)
- [ ] Auto-update portfolio values as markets move
- [ ] Real-time P&L calculations
- [ ] Historical price charts

### Phase 3: Advanced Features
- [ ] Options trading support
- [ ] Portfolio rebalancing simulator
- [ ] Risk metrics (Sharpe ratio, beta, volatility)
- [ ] Social trading (follow top performers)

### Phase 4: ML Integration
- [ ] Price prediction models
- [ ] Sentiment analysis from votes
- [ ] Pattern recognition in trades
- [ ] Automated trading strategies

---

## 🔒 Security

- ✅ **Service Principal authentication** for Zerobus
- ✅ **Environment variable secrets** (no hardcoded credentials)
- ✅ **Input validation** with Pydantic models
- ✅ **SQL injection prevention** via parameterization
- ✅ **Rate limiting** (recommended for production)

---

## 📈 Performance

### Benchmarks (Local Testing)

| Writer | Avg Latency | Throughput | Use Case |
|--------|-------------|------------|----------|
| **Zerobus** | 18-25ms | 40-60 trades/sec | High-velocity production |
| **Direct Delta** | 100-150ms | 8-12 trades/sec | Reliable, immediate feedback |
| **Mock** | <5ms | 200+ trades/sec | Development & testing |

*Note: Production performance will vary based on cluster configuration*

---

## 🤝 Contributing

Contributions welcome! This app demonstrates:
- Modern FastAPI patterns
- Modular writer architecture
- User-centric data submission
- Real-time streaming best practices

---

## 📝 License

This project follows Databricks licensing terms.

---

## 🎓 Learn More

- [Databricks Zerobus Documentation](https://docs.databricks.com/ingestion/lakeflow-connect/zerobus-overview)
- [Original Blog Post](https://community.databricks.com/t5/technical-blog/tutorial-using-databricks-apps-as-a-lambda-with-zerobus-to-write/ba-p/135527)
- [Databricks Apps Guide](https://docs.databricks.com/apps/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

---

## 🙋 Support

For questions or issues:
1. Check the [SQL troubleshooting guide](sql/create_tables.sql)
2. Review the [API documentation](http://localhost:8000/docs)
3. Enable debug logging in `main.py`

---

**Built with ❤️ using Databricks Zerobus | Powered by FastAPI**
