# 🚀 CallCenterAI MLOps - Quick Reference

## One-Line Deploy
```powershell
.\deploy.ps1
```

## Service URLs
```
Agent:      http://localhost:8003/docs
API:        http://localhost:8000/docs
TF-IDF:     http://localhost:8001/docs
Transform:  http://localhost:8002/docs
MLflow:     http://localhost:5000
Prometheus: http://localhost:9090
Grafana:    http://localhost:3000 (admin/admin)
```

## Quick Commands

### Docker
```bash
docker-compose build              # Build all
docker-compose up -d              # Start all
docker-compose down               # Stop all
docker-compose ps                 # Status
docker-compose logs -f api        # View logs
docker-compose restart api        # Restart service
```

### Testing
```powershell
# Predict via Agent
$body = @{text = "Computer broken"; model = "tfidf"} | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8003/predict" -Method Post -Body $body -ContentType "application/json"

# Health check
Invoke-RestMethod -Uri "http://localhost:8000/health"

# Metrics
Invoke-RestMethod -Uri "http://localhost:8000/metrics"
```

### DVC Pipeline
```bash
dvc repro                         # Run pipeline
dvc dag                           # View DAG
dvc push                          # Upload data
dvc pull                          # Download data
```

### MLflow
```bash
mlflow ui --host 0.0.0.0 --port 5000
```

## Architecture
```
User → Agent → TF-IDF/Transformer → Response
             ↓
      Prometheus → Grafana
             ↓
          MLflow
```

## Metrics
- `api_requests_total` - Request count
- `api_request_latency_seconds` - Latency
- `predictions_total` - Predictions by class
- `api_errors_total` - Errors

## Files Structure
```
docker/                  # Dockerfiles
monitoring/             # Prometheus + Grafana configs
.github/workflows/      # CI/CD pipeline
src/agent/             # Agent service
docker-compose.yml     # Orchestration
deploy.ps1            # Deployment script
```

## Troubleshooting
```powershell
# Port in use
netstat -ano | findstr ":8000"
taskkill /PID <pid> /F

# Restart clean
docker-compose down
docker-compose up -d --build

# Check logs
docker-compose logs -f
```

## CI/CD Stages
1. Lint (black, flake8, pylint)
2. Test (pytest + coverage)
3. Build (Docker images)
4. Security (Trivy scan)
5. Train (DVC pipeline)
6. Deploy (docker-compose)
7. Register (MLflow Production)

## For Professor Demo
1. Run: `.\deploy.ps1`
2. Open: http://localhost:3000 (Grafana)
3. Test: Run prediction command
4. Show: Metrics in Grafana dashboard
5. Explain: CI/CD in `.github/workflows/mlops-pipeline.yml`

---
**Full docs**: PHASE4_5_GUIDE.md  
**Summary**: PHASE4_5_SUMMARY.md
