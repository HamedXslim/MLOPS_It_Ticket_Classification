# 🚀 Complete Launch Guide - CallCenterAI

**For Professor/Evaluator**: Step-by-step guide to run and validate the complete project

---

## 📋 Pre-Flight Checklist

Before starting, ensure you have:

- [x] Docker Desktop installed (version 20.10+)
- [x] Docker Compose installed (version 2.0+)
- [x] PowerShell 5.1+ (Windows) or Bash (Linux/Mac)
- [x] 8GB RAM available
- [x] 20GB disk space free
- [x] Internet connection (for first-time image pulls)

**System Check**:
```powershell
# Verify Docker
docker --version        # Should show 20.10+
docker-compose --version  # Should show 2.0+

# Check resources
docker system df        # Check disk space

# Ensure Docker daemon is running
docker ps              # Should not error
```

---

## 🎯 Launch Method 1: Automated Deployment (Recommended)

### Step 1: Clone Repository

```powershell
# Clone from GitHub
git clone https://github.com/HamedXslim/MLOPS_It_Ticket_Classification.git

# Navigate to project
cd MLOPS_It_Ticket_Classification

# Verify structure
ls
```

**Expected output**: You should see files like `docker-compose.yml`, `deploy.ps1`, `README.md`, etc.

### Step 2: Run Automated Deployment

```powershell
# Execute deployment script
.\deploy.ps1
```

**What this does**:
1. ✅ Builds all 4 Docker images (api, tfidf, transformer, agent)
2. ✅ Starts all 7 services (api, tfidf, transformer, agent, mlflow, prometheus, grafana)
3. ✅ Runs health checks on each service
4. ✅ Validates service connectivity
5. ✅ Displays access URLs

**Expected output**:
```
🚀 CallCenterAI Deployment Script
================================

✅ Building Docker images...
✅ Starting services...
✅ Waiting for services to be healthy...
✅ All services are running!

Access your services:
- Main API: http://localhost:8000/docs
- Agent Service: http://localhost:8003/docs
- MLflow UI: http://localhost:5000
- Grafana: http://localhost:3000
- Prometheus: http://localhost:9090

✅ Deployment complete!
```

### Step 3: Verify Services

```powershell
# Check all services are running
docker-compose ps

# Expected: All services show "Up (healthy)"
```

**Service Status Table**:
| Service | Port | Status | Health |
|---------|------|--------|--------|
| api | 8000 | Up | Healthy |
| tfidf-service | 8001 | Up | Healthy |
| transformer-service | 8002 | Up | Healthy |
| agent | 8003 | Up | Healthy |
| mlflow | 5000 | Up | Healthy |
| prometheus | 9090 | Up | Healthy |
| grafana | 3000 | Up | Healthy |

---

## 🎯 Launch Method 2: Manual Step-by-Step

### Step 1: Build Images

```powershell
# Build all images
docker-compose build

# Or build individually
docker-compose build api
docker-compose build tfidf-service
docker-compose build transformer-service
docker-compose build agent
```

**Expected**: 4 images built successfully (~5-10 minutes first time)

### Step 2: Start Services

```powershell
# Start all services in detached mode
docker-compose up -d

# View logs (optional)
docker-compose logs -f
```

### Step 3: Wait for Health Checks

```powershell
# Check status every few seconds
docker-compose ps

# Wait until all show "Up (healthy)"
# This may take 1-2 minutes
```

### Step 4: Manual Health Verification

```powershell
# Test API
curl http://localhost:8000/health

# Test Agent
curl http://localhost:8003/health

# Test TF-IDF service
curl http://localhost:8001/health

# Test Transformer service
curl http://localhost:8002/health
```

**Expected response** (each endpoint):
```json
{
  "status": "healthy",
  "service": "api",
  "timestamp": "2025-12-08T...",
  "version": "1.0.0"
}
```

---

## ✅ Validation Steps

### Validation 1: API Prediction Test

```powershell
# Single prediction via curl
curl -X POST http://localhost:8000/predict `
  -H "Content-Type: application/json" `
  -d '{"text": "My computer won''t start and screen is black"}'
```

**Expected response**:
```json
{
  "text": "My computer won't start and screen is black",
  "prediction": "Hardware",
  "confidence": 0.89,
  "model": "tfidf_svm",
  "timestamp": "2025-12-08T..."
}
```

### Validation 2: Batch Prediction Test

```powershell
curl -X POST http://localhost:8000/predict/batch `
  -H "Content-Type: application/json" `
  -d '{
    "texts": [
      "Computer hardware failure",
      "Need password reset",
      "Network connectivity issue"
    ]
  }'
```

**Expected**: 3 predictions returned with confidence scores

### Validation 3: Agent Routing Test

```powershell
# Test agent with simple text (should route to TF-IDF)
curl -X POST http://localhost:8003/predict `
  -H "Content-Type: application/json" `
  -d '{"text": "Computer broken", "model": "tfidf"}'

# Test agent with complex text (can route to Transformer)
curl -X POST http://localhost:8003/predict `
  -H "Content-Type: application/json" `
  -d '{"text": "Je ne peux pas accéder à mon ordinateur", "model": "transformer"}'
```

### Validation 4: Use Quick Test Script

```powershell
# Run the automated test script
python quick_test.py
```

**Expected output**:
```
🩺 Testing API Health...
✅ Status: healthy
✅ Model Loaded: True

🔍 Testing Single Prediction...
📝 'My computer won't start and the screen...'
   → Hardware (89.2% confidence)
...
✅ All tests passed!
```

### Validation 5: Interactive Testing

```powershell
# Run interactive test
python interactive_test.py
```

**Usage**: Type tickets and see real-time predictions

### Validation 6: Web Interface

```powershell
# Open in browser
Start-Process http://localhost:8000/../web_interface.html
```

Or navigate to `web_interface.html` and open in browser.

---

## 📊 Access Dashboards

### MLflow Experiment Tracking

```powershell
# Open MLflow UI
Start-Process http://localhost:5000
```

**What to check**:
1. Click "Experiments" → See training runs
2. Click a run → View metrics (accuracy, F1, etc.)
3. Click "Models" → See registered models
4. Verify TF-IDF and Transformer models are registered

### Grafana Monitoring Dashboard

```powershell
# Open Grafana
Start-Process http://localhost:3000
```

**Login**:
- Username: `admin`
- Password: `admin`

**What to check**:
1. Go to "Dashboards" → "CallCenterAI - API Performance"
2. See 7 panels with metrics
3. Make predictions (use quick_test.py) → Watch metrics update
4. Verify panels show:
   - Request rate
   - Latency (p50, p95, p99)
   - Predictions by class
   - Error rate
   - Confidence distribution

### Prometheus Metrics

```powershell
# Open Prometheus
Start-Process http://localhost:9090
```

**What to check**:
1. Go to "Status" → "Targets"
2. All 4 targets should be "UP":
   - api (8000)
   - tfidf-service (8001)
   - transformer-service (8002)
   - agent (8003)
3. Go to "Graph" → Query: `api_requests_total` → Execute
4. Should show request metrics

### API Documentation

```powershell
# Open interactive API docs
Start-Process http://localhost:8000/docs
```

**What to check**:
1. See all endpoints listed:
   - `GET /` - Root
   - `GET /health` - Health check
   - `POST /predict` - Single prediction
   - `POST /predict/batch` - Batch prediction
   - `GET /classes` - Available categories
   - `GET /metrics` - Prometheus metrics
2. Try "Try it out" on `/predict` endpoint
3. Submit: `{"text": "computer issue"}`
4. See prediction response

---

## 🧪 Run Test Suite

### Unit Tests

```powershell
# Run all tests
docker-compose exec api pytest tests/ -v

# Run with coverage
docker-compose exec api pytest tests/ -v --cov=src --cov-report=html

# Run specific test file
docker-compose exec api pytest tests/test_agent.py -v
```

**Expected output**:
```
tests/test_preprocessing.py::TestTextPreprocessor::test_clean_text_basic PASSED
tests/test_preprocessing.py::TestTextPreprocessor::test_clean_text_urls PASSED
...
tests/test_agent.py::TestAgentService::test_health_check PASSED
tests/test_agent.py::TestAgentService::test_predict_validation PASSED
...

========== 40 passed in 12.34s ==========
```

### Integration Tests

```powershell
# Run API integration tests
docker-compose exec api pytest tests/test_api_integration.py -v
```

**Expected**: All API contract tests pass

### Coverage Report

```powershell
# Generate coverage report
docker-compose exec api pytest --cov=src --cov-report=html

# Open coverage report (in htmlcov/index.html)
Start-Process htmlcov/index.html
```

**Expected**: 85%+ coverage

---

## 🔍 Verify MLOps Features

### Verify DVC Pipeline

```powershell
# Check DVC status
dvc status

# Reproduce pipeline (if needed)
dvc repro

# Check pipeline
dvc dag
```

**Expected**: Pipeline with stages: prepare → train_tfidf → train_transformer

### Verify MLflow Tracking

```powershell
# List experiments
docker-compose exec api mlflow experiments list

# View runs
docker-compose exec api mlflow runs list --experiment-name tfidf_svm_training
```

**Expected**: Experiments and runs listed

### Verify Docker Images

```powershell
# List built images
docker images | Select-String "callcenterai"

# Expected images:
# - callcenterai-api
# - callcenterai-tfidf
# - callcenterai-transformer
# - callcenterai-agent
```

### Verify CI/CD Pipeline

1. Go to GitHub: https://github.com/HamedXslim/MLOPS_It_Ticket_Classification
2. Click "Actions" tab
3. Should see workflows:
   - ✅ Lint
   - ✅ Test
   - ✅ Build
   - ✅ Security Scan (Trivy)
   - ✅ Train
   - ✅ Deploy Staging
   - ✅ Deploy Production

---

## 📈 Performance Benchmarks

### Latency Test

```powershell
# Test TF-IDF latency (should be ~50ms)
Measure-Command {
  curl -X POST http://localhost:8001/predict `
    -H "Content-Type: application/json" `
    -d '{"text": "computer issue"}' | Out-Null
}

# Test Transformer latency (should be ~150ms)
Measure-Command {
  curl -X POST http://localhost:8002/predict `
    -H "Content-Type: application/json" `
    -d '{"text": "computer issue"}' | Out-Null
}
```

### Throughput Test

```powershell
# Batch of 10 tickets
$tickets = @(
  "hardware failure",
  "password reset",
  "network issue",
  "storage problem",
  "email not working",
  "security concern",
  "payroll question",
  "software bug",
  "printer issue",
  "access denied"
)

Measure-Command {
  curl -X POST http://localhost:8000/predict/batch `
    -H "Content-Type: application/json" `
    -d (@{texts=$tickets} | ConvertTo-Json) | Out-Null
}

# Should complete in < 1 second
```

---

## 🐛 Troubleshooting

### Issue: Services not starting

**Check**:
```powershell
# View logs
docker-compose logs

# Check specific service
docker-compose logs api
docker-compose logs tfidf-service
```

**Solution**: Ensure sufficient resources (8GB RAM, 20GB disk)

### Issue: Health checks failing

**Check**:
```powershell
# View service status
docker-compose ps

# Check logs
docker-compose logs -f api
```

**Solution**: 
- Wait 2-3 minutes for models to load
- Check if port 8000/8001/8002/8003 are available

### Issue: Predictions failing

**Check**:
```powershell
# Test health endpoint
curl http://localhost:8000/health

# Check model loaded
curl http://localhost:8000/health | jq '.model_loaded'
```

**Solution**:
- Ensure artifacts exist in `artifacts/models/`
- Check logs for model loading errors

### Issue: Docker build fails

**Solution**:
```powershell
# Clean Docker cache
docker system prune -a

# Rebuild with no cache
docker-compose build --no-cache

# Restart Docker Desktop
```

### Issue: Ports already in use

**Check**:
```powershell
# Find process using port
netstat -ano | findstr :8000
```

**Solution**:
- Stop conflicting process
- Or modify ports in `docker-compose.yml`

---

## 🛑 Shutdown & Cleanup

### Stop Services

```powershell
# Stop all services (preserves data)
docker-compose stop

# Stop and remove containers (preserves data)
docker-compose down

# Remove everything including volumes (DELETES data)
docker-compose down -v
```

### Clean Docker Resources

```powershell
# Remove unused images
docker image prune

# Remove all unused resources
docker system prune

# Full cleanup (WARNING: removes everything)
docker system prune -a --volumes
```

---

## 📚 Additional Resources

### Documentation Files

1. **README.md** - Main project documentation
2. **PROJECT_COMPLETION_REPORT.md** - Complete status report
3. **MLFLOW_REPORT.md** - Experiment tracking results
4. **DOCKERIZATION_EXPLAINED.md** - Docker deep dive
5. **PHASE4_5_GUIDE.md** - MLOps phases walkthrough
6. **API_USAGE_GUIDE.md** - API reference
7. **ARCHITECTURE.md** - System architecture
8. **DEMO_GUIDE.md** - Presentation preparation

### Quick Commands Reference

```powershell
# Start everything
.\deploy.ps1

# Stop everything
docker-compose down

# View logs
docker-compose logs -f

# Run tests
docker-compose exec api pytest tests/ -v

# Check status
docker-compose ps

# Restart service
docker-compose restart api

# View resource usage
docker stats
```

---

## ✅ Validation Checklist for Professor

Use this checklist to verify the project:

### Basic Functionality ✅
- [ ] All 7 services start successfully
- [ ] All health checks pass
- [ ] Single prediction works
- [ ] Batch prediction works
- [ ] API documentation accessible

### MLOps Features ✅
- [ ] MLflow UI shows experiments
- [ ] Model registry has 2 models
- [ ] DVC pipeline defined (dvc.yaml)
- [ ] Grafana dashboard shows metrics
- [ ] Prometheus scraping all services

### CI/CD ✅
- [ ] GitHub Actions pipeline exists
- [ ] All 7 stages defined (lint, test, build, security, train, deploy)
- [ ] Trivy security scan configured
- [ ] Tests run automatically

### Code Quality ✅
- [ ] 40+ tests pass
- [ ] Coverage > 85%
- [ ] Code formatted (Black, Flake8)
- [ ] No critical errors

### Documentation ✅
- [ ] README complete with launch instructions
- [ ] MLFLOW_REPORT.md with metrics
- [ ] DOCKERIZATION_EXPLAINED.md detailed
- [ ] Architecture documented

### IA Agent ✅
- [ ] Agent service running (port 8003)
- [ ] Routing logic implemented
- [ ] PII scrubbing functional
- [ ] Choice explanation provided

### Performance ✅
- [ ] Model accuracy > 80%
- [ ] TF-IDF inference < 100ms
- [ ] Transformer inference < 200ms
- [ ] Batch processing works

---

## 🎓 Expected Results Summary

After following this guide, you should have:

1. ✅ **7 running services** (all healthy)
2. ✅ **Working predictions** (via API, scripts, web interface)
3. ✅ **Monitoring active** (Grafana showing metrics)
4. ✅ **MLflow tracking** (experiments visible)
5. ✅ **Tests passing** (40+ tests, 85% coverage)
6. ✅ **Documentation complete** (8 comprehensive guides)
7. ✅ **CI/CD configured** (7-stage pipeline)
8. ✅ **Models performing** (84%+ accuracy)

**Total Time to Launch**: ~5-10 minutes (first time with image builds)  
**Total Time to Validate**: ~15-20 minutes (following all steps)

---

## 🏆 Success Criteria

You'll know everything is working when:

✅ `docker-compose ps` shows all services "Up (healthy)"  
✅ `quick_test.py` runs without errors  
✅ Grafana dashboard shows live metrics  
✅ MLflow UI displays experiments  
✅ Pytest shows 40+ tests passed  
✅ API docs accessible at localhost:8000/docs  
✅ Predictions return correct format with confidence scores  

---

## 📞 Support

If you encounter any issues:

1. Check logs: `docker-compose logs -f`
2. Review troubleshooting section above
3. Consult DOCKERIZATION_EXPLAINED.md
4. Check GitHub Issues (if applicable)

---

**Launch Guide Version**: 1.0  
**Last Updated**: December 8, 2025  
**Project**: CallCenterAI - Complete MLOps System  
**Status**: ✅ Production Ready

**🚀 Ready to launch! Follow the steps above and validate the complete MLOps system.**
