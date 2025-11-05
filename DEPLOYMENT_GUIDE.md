# 🚀 Deployment Guide - Portfolio Battle Arena

Complete step-by-step guide to deploy Portfolio Battle Arena to Databricks Apps.

---

## 📋 Prerequisites Checklist

- [ ] Databricks workspace with Unity Catalog enabled
- [ ] Databricks CLI installed and configured
- [ ] Service Principal created for the app
- [ ] SQL warehouse available and running
- [ ] Python 3.9+ installed locally

---

## Step 1: Create Service Principal

```sql
-- In Databricks SQL or notebook
CREATE SERVICE PRINCIPAL 'portfolio-service-principal';
```

**Get the credentials:**
1. Go to Databricks Console → Settings → Identity & Access
2. Click on Service Principals
3. Select your service principal
4. Generate OAuth secret
5. Save `Client ID` and `Client Secret`

---

## Step 2: Setup Delta Tables

Run the SQL script to create tables:

```bash
# Copy the content of sql/create_tables.sql
# Run in Databricks SQL Editor or notebook
```

**Grant permissions to Service Principal:**

```sql
GRANT USE_CATALOG ON CATALOG fintech_demo 
    TO `portfolio-service-principal`;

GRANT USE_SCHEMA ON SCHEMA fintech_demo.portfolio 
    TO `portfolio-service-principal`;

GRANT SELECT, MODIFY ON TABLE fintech_demo.portfolio.user_trades 
    TO `portfolio-service-principal`;

GRANT SELECT, MODIFY ON TABLE fintech_demo.portfolio.portfolio_snapshots 
    TO `portfolio-service-principal`;

GRANT SELECT, MODIFY ON TABLE fintech_demo.portfolio.sentiment_votes 
    TO `portfolio-service-principal`;
```

**Verify tables exist:**

```sql
SHOW TABLES IN fintech_demo.portfolio;
```

---

## Step 3: Configure Application

### Update app.yaml

```yaml
env:
  - name: DATABRICKS_CLIENT_ID
    value: your-actual-client-id-here
  
  - name: DATABRICKS_CLIENT_SECRET
    value: your-actual-client-secret-here
  
  - name: DATABRICKS_WAREHOUSE_ID
    value: your-sql-warehouse-id-here
```

### Update databricks.yml

```yaml
resources:
  apps:
    portfolio-battle-arena:
      permissions:
        - service_principal_name: "portfolio-service-principal"
          level: CAN_MANAGE
```

---

## Step 4: Test Locally

Before deploying to Databricks, test locally:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
uvicorn main:app --reload --port 8000

# In another terminal, test the health endpoint
curl http://localhost:8000/health

# Open browser
open http://localhost:8000
```

**Test a trade submission:**

```bash
curl -X POST http://localhost:8000/api/v1/submit-trade \
  -H "Content-Type: application/json" \
  -d '{
    "trades": [{
      "username": "TestUser",
      "symbol": "AAPL",
      "action": "BUY",
      "quantity": 10,
      "entry_price": 175.50,
      "writer_type": "mock"
    }]
  }'
```

---

## Step 5: Deploy to Databricks

### Option A: Using Databricks CLI

```bash
# Configure Databricks CLI (if not already done)
databricks configure

# Deploy the app
databricks apps deploy portfolio-battle-arena \
  --source-code-path .

# Check deployment status
databricks apps list
```

### Option B: Using Bundle

```bash
# Validate bundle configuration
databricks bundle validate

# Deploy to dev environment
databricks bundle deploy -t dev

# Deploy to production
databricks bundle deploy -t prod
```

---

## Step 6: Verify Deployment

### Check App Status

```bash
# Get app details
databricks apps get portfolio-battle-arena

# View app logs
databricks apps logs portfolio-battle-arena
```

### Access the App

1. Go to Databricks Console → Apps
2. Find "portfolio-battle-arena"
3. Click to open the URL
4. Submit a test trade

### Verify Data in Delta

```sql
-- Check recent trades
SELECT * FROM fintech_demo.portfolio.user_trades 
ORDER BY timestamp DESC 
LIMIT 10;

-- Check writer performance
SELECT 
    writer_type,
    COUNT(*) as trade_count,
    COUNT(DISTINCT username) as unique_users
FROM fintech_demo.portfolio.user_trades
GROUP BY writer_type;
```

---

## 🔍 Troubleshooting

### Issue: "Zerobus writer not available"

**Solution:**
1. Verify Service Principal credentials are set in `app.yaml`
2. Check permissions on Delta tables
3. Ensure table is Zerobus-compatible (no advanced features)

```sql
-- Check table properties
DESCRIBE EXTENDED fintech_demo.portfolio.user_trades;
```

### Issue: "Direct Delta writer timeout"

**Solution:**
1. Check SQL warehouse is running
2. Verify `DATABRICKS_WAREHOUSE_ID` is correct
3. Increase timeout in writer configuration

### Issue: "Permission denied"

**Solution:**
```sql
-- Re-grant all permissions
GRANT ALL PRIVILEGES ON SCHEMA fintech_demo.portfolio 
    TO `portfolio-service-principal`;
```

### Issue: App crashes on startup

**Check logs:**
```bash
databricks apps logs portfolio-battle-arena --tail 100
```

**Common causes:**
- Missing environment variables
- Table doesn't exist
- Invalid credentials

---

## 🎯 Post-Deployment Testing

### Test Suite

1. **Health Check**
   ```bash
   curl https://your-app-url/health
   ```

2. **Writer Status**
   ```bash
   curl https://your-app-url/debug/writer-status
   ```

3. **Submit Test Trade**
   ```bash
   curl -X POST https://your-app-url/api/v1/submit-trade \
     -H "Content-Type: application/json" \
     -d '{
       "trades": [{
         "username": "DeploymentTest",
         "symbol": "TSLA",
         "action": "BUY",
         "quantity": 5,
         "entry_price": 210.00,
         "writer_type": "zerobus"
       }]
     }'
   ```

4. **Verify in Delta**
   ```sql
   SELECT * FROM fintech_demo.portfolio.user_trades 
   WHERE username = 'DeploymentTest';
   ```

---

## 🔐 Security Best Practices

1. **Rotate credentials** regularly
2. **Use workspace secrets** instead of hardcoded values
3. **Limit Service Principal permissions** to minimum required
4. **Enable audit logging** for compliance
5. **Set up rate limiting** for production

---

## 📊 Monitoring

### Key Metrics to Track

1. **Request rate** - trades per minute
2. **Response time** - p50, p95, p99 latency
3. **Error rate** - failed trade submissions
4. **Writer performance** - Zerobus vs Direct Delta
5. **Table growth** - rows added per hour

### Setup Alerts

Monitor in Databricks:
- App CPU/memory usage
- SQL warehouse query times
- Delta table size growth

---

## 🚀 Scaling for Production

### For High Traffic

1. **Increase app resources** in `app.yaml`:
   ```yaml
   resources:
     cpu: "4"
     memory: "8Gi"
   ```

2. **Enable auto-scaling** on SQL warehouse

3. **Use Delta Lake optimizations**:
   ```sql
   ALTER TABLE fintech_demo.portfolio.user_trades 
   SET TBLPROPERTIES (
     'delta.autoOptimize.optimizeWrite' = 'true',
     'delta.autoOptimize.autoCompact' = 'true'
   );
   ```

4. **Add caching layer** for leaderboard queries

5. **Implement connection pooling** for writers

---

## 📝 Maintenance

### Regular Tasks

- **Weekly:** Review app logs for errors
- **Monthly:** Optimize Delta tables (`OPTIMIZE`, `VACUUM`)
- **Quarterly:** Review permissions and access
- **Yearly:** Rotate Service Principal credentials

---

## ✅ Deployment Checklist

- [ ] Service Principal created and credentials saved
- [ ] Delta tables created and verified
- [ ] Permissions granted to Service Principal
- [ ] app.yaml updated with credentials
- [ ] Local testing completed successfully
- [ ] App deployed to Databricks
- [ ] Health check passing
- [ ] Test trade submitted via web UI
- [ ] Data verified in Delta tables
- [ ] Monitoring and alerts configured
- [ ] Documentation updated with app URL

---

**Your Portfolio Battle Arena is now live! 🎉**

Share the URL with your audience and watch the trades stream in real-time!
