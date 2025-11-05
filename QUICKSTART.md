# ⚡ Quick Start - Portfolio Battle Arena

Get up and running in 5 minutes!

---

## 🚀 Fastest Path to Demo

### Step 1: Install & Run (30 seconds)
```bash
cd portfolio-battle-arena
pip install -r requirements.txt
python3 -m uvicorn main:app --reload --port 8000
```

### Step 2: Open Browser
```
http://localhost:8000
```

### Step 3: Submit Your First Trade
1. Username: `YourName`
2. Symbol: `AAPL`
3. Action: `BUY`
4. Quantity: `100`
5. Price: `$175.50`
6. Writer: `Mock (Testing)`
7. Click **"Stream Trade to Delta"**

### Step 4: See Results
- ✅ Trade confirmed in ~5ms
- 📊 Performance metrics displayed
- 🎯 Mock writer used (no persistence)

**Congratulations! You just streamed your first trade! 🎉**

---

## 📚 What to Explore Next

### Try Different Writers
```python
# Mock (fastest, no persistence)
writer_type: "mock"

# Direct Delta (SQL-based, needs config)
writer_type: "direct_delta"

# Zerobus (high-speed, needs credentials)
writer_type: "zerobus"
```

### Check the API Docs
```
http://localhost:8000/docs
```

### Test with cURL
```bash
curl -X POST http://localhost:8000/api/v1/submit-trade \
  -H "Content-Type: application/json" \
  -d '{
    "trades": [{
      "username": "TestUser",
      "symbol": "TSLA",
      "action": "BUY",
      "quantity": 50,
      "entry_price": 210.00,
      "writer_type": "mock"
    }]
  }'
```

---

## 🏗️ Deploy to Databricks

### Prerequisites
1. Databricks workspace
2. Service Principal created
3. Unity Catalog enabled

### Quick Deploy
```bash
# 1. Setup tables
# Run sql/create_tables.sql in Databricks SQL

# 2. Configure credentials in app.yaml
# Add your CLIENT_ID and CLIENT_SECRET

# 3. Deploy
databricks apps deploy portfolio-battle-arena

# 4. Open the app URL from Databricks Console
```

---

## 🆘 Troubleshooting

### App won't start?
```bash
# Check Python version (need 3.9+)
python3 --version

# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Port 8000 already in use?
```bash
# Use different port
uvicorn main:app --reload --port 8080
```

### Writers not available?
- **Mock**: Always available
- **Direct Delta**: Needs `DATABRICKS_WAREHOUSE_ID`
- **Zerobus**: Needs Service Principal credentials

---

## 🎯 Common Use Cases

### Demo to Customers
1. Run locally with mock writer
2. Show real-time streaming
3. Compare writer performance
4. Explain Zerobus benefits

### Development Testing
1. Use mock writer for speed
2. Test API endpoints
3. Validate data models
4. Profile performance

### Production Deployment
1. Setup Service Principal
2. Create Delta tables
3. Configure Zerobus credentials
4. Deploy to Databricks Apps
5. Monitor performance

---

## 📖 Full Documentation

- **README.md** - Complete user guide
- **DEPLOYMENT_GUIDE.md** - Production deployment
- **IMPLEMENTATION_SUMMARY.md** - Technical details
- **sql/create_tables.sql** - Table schemas

---

## 💡 Pro Tips

1. **Start with Mock Writer** - No setup needed, instant results
2. **Check /debug/writer-status** - See which writers are available
3. **Use API Docs** - Auto-generated at `/docs`
4. **Run test_app.py** - Automated test suite
5. **Read the logs** - Comprehensive structured logging

---

## 🎮 Have Fun!

Portfolio Battle Arena makes streaming data **interactive** and **fun**!

- 🏆 Compete on leaderboards
- 📈 Build your portfolio
- ⚡ Experience Zerobus speed
- 🎓 Learn fintech concepts

**Ready to stream? Let's go! 🚀**
