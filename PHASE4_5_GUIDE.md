# 🐳 Phase 4 & 5: Containerization & MLOps

Complete guide for deploying CallCenterAI with Docker, monitoring, and CI/CD.

---

## 📋 Table of Contents

- [Phase 4: Containerization](#phase-4-containerization)
- [Phase 5: MLOps](#phase-5-mlops)
- [Quick Start](#quick-start)
- [Monitoring](#monitoring)
- [CI/CD Pipeline](#cicd-pipeline)

---

## 🐳 Phase 4: Containerization

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Docker Network                          │
│                                                             │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐            │
│  │  Agent   │───▶│  TF-IDF  │    │Transform.│            │
│  │  :8003   │    │  :8001   │    │  :8002   │            │
│  └──────────┘    └──────────┘    └──────────┘            │
│       │                                                     │
│       ├────────────────┬──────────────────┐               │
│       ▼                ▼                  ▼                │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐            │
│  │ Prometh. │    │  MLflow  │    │ Grafana  │            │
│  │  :9090   │    │  :5000   │    │  :3000   │            │
│  └──────────┘    └──────────┘    └──────────┘            │
└─────────────────────────────────────────────────────────────┘
```

### Services

| Service | Port | Description |
|---------|------|-------------|
| **Agent** | 8003 | Routes requests to appropriate model |
| **TF-IDF** | 8001 | TF-IDF + SVM inference service |
| **Transformer** | 8002 | DistilBERT inference service |
| **API** | 8000 | Main FastAPI application |
| **MLflow** | 5000 | Experiment tracking & model registry |
| **Prometheus** | 9090 | Metrics collection |
| **Grafana** | 3000 | Visualization dashboards |

---

## 🚀 Quick Start

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- 8GB RAM minimum
- 20GB disk space

### 1. Clone and Prepare

```bash
cd "C:\Users\wsi\Desktop\Mlops"

# Ensure model artifacts exist
ls artifacts/models/tfidf_svm/model.pkl
ls data/processed/
```

### 2. Build All Services

```powershell
# Build all Docker images
docker-compose build

# Or build individual services
docker-compose build agent
docker-compose build tfidf-service
docker-compose build transformer-service
```

### 3. Start All Services

```powershell
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### 4. Verify Services

```powershell
# Health checks
Invoke-RestMethod -Uri "http://localhost:8003/health"  # Agent
Invoke-RestMethod -Uri "http://localhost:8001/health"  # TF-IDF
Invoke-RestMethod -Uri "http://localhost:8000/health"  # API
Invoke-RestMethod -Uri "http://localhost:5000/health"  # MLflow

# Test prediction via agent
$body = @{
    text = "My computer won't start"
    model = "tfidf"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8003/predict" -Method Post -Body $body -ContentType "application/json"
```

### 5. Access Dashboards

- **API Documentation**: http://localhost:8000/docs
- **Agent Service**: http://localhost:8003/docs
- **MLflow UI**: http://localhost:5000
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)

---

## 📊 Phase 5: MLOps

### DVC Pipeline

The `dvc.yaml` defines the complete ML pipeline:

```yaml
stages:
  prepare_data → train_tfidf_svm → train_transformer → evaluate_models
```

**Run the pipeline:**

```bash
# Run entire pipeline
dvc repro

# Run specific stage
dvc repro train_tfidf_svm

# Visualize pipeline
dvc dag
```

### MLflow Experiment Tracking

**Automatic tracking during training:**

```python
# Already integrated in src/training/train_*.py
import mlflow

with mlflow.start_run(run_name="tfidf_svm_v1"):
    mlflow.log_params(config)
    mlflow.log_metrics({"accuracy": 0.84, "f1_score": 0.843})
    mlflow.sklearn.log_model(model, "model")
```

**View experiments:**

```bash
# Start MLflow UI
mlflow ui --host 0.0.0.0 --port 5000

# Or with Docker
docker-compose up mlflow
```

### Model Registry

**Register model to Production:**

```python
import mlflow
from mlflow.tracking import MlflowClient

client = MlflowClient()

# Register model
model_uri = "runs:/<run_id>/model"
mlflow.register_model(model_uri, "CallCenterAI-Classifier")

# Transition to Production
client.transition_model_version_stage(
    name="CallCenterAI-Classifier",
    version=1,
    stage="Production"
)
```

---

## 📈 Monitoring

### Prometheus Metrics

The API exposes metrics at `/metrics`:

```bash
curl http://localhost:8000/metrics
```

**Key metrics:**

- `api_requests_total` - Total requests by endpoint/status
- `api_request_latency_seconds` - Request latency histogram
- `predictions_total` - Predictions by model/class
- `prediction_confidence` - Confidence score distribution
- `api_errors_total` - Errors by endpoint/type
- `model_loaded` - Model load status

### Grafana Dashboard

1. **Access Grafana**: http://localhost:3000
2. **Login**: admin / admin
3. **Dashboard**: "CallCenterAI - API Performance"

**Dashboard panels:**

- Request Rate (req/s)
- Latency percentiles (p50, p95, p99)
- Predictions by class
- Error rate
- Success rate gauge
- Model load status

**Custom queries:**

```promql
# Average latency by endpoint
avg(rate(api_request_latency_seconds_sum[5m])) by (endpoint)
/ avg(rate(api_request_latency_seconds_count[5m])) by (endpoint)

# Success rate
(sum(rate(api_requests_total{status="success"}[5m])) 
/ sum(rate(api_requests_total[5m]))) * 100

# Error rate
rate(api_errors_total[5m])
```

---

## 🔄 CI/CD Pipeline

### GitHub Actions Workflow

Located at `.github/workflows/mlops-pipeline.yml`

**Pipeline stages:**

```
1. Lint & Code Quality
   ├─ Black formatter
   ├─ isort imports
   ├─ Flake8 linting
   └─ Pylint

2. Unit Tests
   ├─ pytest with coverage
   └─ Upload to Codecov

3. Build Docker Images
   ├─ Build all 4 services
   ├─ Push to GitHub Registry
   └─ Cache layers

4. Security Scan
   ├─ Trivy vulnerability scan
   └─ Upload to Security tab

5. Train Models (DVC)
   ├─ Pull data with DVC
   ├─ Run dvc repro
   └─ Push outputs

6. Deploy to Production
   ├─ docker-compose up
   └─ Health checks

7. MLflow Model Registry
   └─ Register to Production
```

### Setup GitHub Actions

**1. Add secrets to GitHub:**

```bash
# Settings → Secrets → Actions → New repository secret

MLFLOW_TRACKING_URI=http://your-mlflow-server:5000
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
SLACK_WEBHOOK=https://hooks.slack.com/services/...
```

**2. Enable GitHub Container Registry:**

```bash
# Settings → Actions → General
# Enable "Read and write permissions"
```

**3. Trigger workflow:**

```bash
# Push to main
git add .
git commit -m "Implement Phase 4 & 5"
git push origin main

# Or manually trigger
# Actions → MLOps CI/CD Pipeline → Run workflow
```

### Local Testing

**Run lint checks:**

```bash
black --check src/ tests/
isort --check src/ tests/
flake8 src/ tests/ --max-line-length=120
pylint src/ --fail-under=7.0
```

**Run tests:**

```bash
pytest tests/ -v --cov=src --cov-report=html
```

**Build and scan locally:**

```bash
# Build image
docker build -t callcenterai-api -f docker/Dockerfile.api .

# Scan with Trivy
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
  aquasec/trivy image callcenterai-api:latest
```

---

## 🎯 Usage Examples

### 1. Make Prediction via Agent

```python
import requests

# Route to TF-IDF model
response = requests.post("http://localhost:8003/predict", json={
    "text": "My laptop won't turn on",
    "model": "tfidf"
})
print(response.json())

# Route to Transformer model
response = requests.post("http://localhost:8003/predict", json={
    "text": "Need help with payroll",
    "model": "transformer"
})
print(response.json())
```

### 2. View Metrics

```python
import requests

# Get Prometheus metrics
metrics = requests.get("http://localhost:8000/metrics").text
print(metrics)

# Query Prometheus
query = "api_requests_total"
response = requests.get(
    "http://localhost:9090/api/v1/query",
    params={"query": query}
)
print(response.json())
```

### 3. Track Experiment

```python
import mlflow

mlflow.set_tracking_uri("http://localhost:5000")
mlflow.set_experiment("CallCenterAI-TfidfSVM")

with mlflow.start_run():
    mlflow.log_param("model", "tfidf_svm")
    mlflow.log_metric("accuracy", 0.843)
```

---

## 🐛 Troubleshooting

### Service Won't Start

```bash
# Check logs
docker-compose logs service-name

# Restart specific service
docker-compose restart tfidf-service

# Rebuild without cache
docker-compose build --no-cache api
```

### Port Already in Use

```powershell
# Check what's using port
netstat -ano | findstr ":8000"

# Kill process
taskkill /PID <pid> /F
```

### Memory Issues

```bash
# Check resource usage
docker stats

# Limit memory in docker-compose.yml
deploy:
  resources:
    limits:
      memory: 2G
```

### Model Not Found

```bash
# Ensure model exists
ls artifacts/models/tfidf_svm/model.pkl

# Mount volume correctly
volumes:
  - ./artifacts:/app/artifacts
```

---

## 📚 Additional Resources

- **Docker Docs**: https://docs.docker.com/
- **Prometheus**: https://prometheus.io/docs/
- **Grafana**: https://grafana.com/docs/
- **MLflow**: https://mlflow.org/docs/
- **DVC**: https://dvc.org/doc
- **GitHub Actions**: https://docs.github.com/actions

---

## ✅ Checklist

### Phase 4 - Containerization
- [x] Create Dockerfile.api
- [x] Create Dockerfile.tfidf
- [x] Create Dockerfile.transformer
- [x] Create Dockerfile.agent
- [x] Create docker-compose.yml
- [x] Add Prometheus metrics to API
- [x] Configure service networking
- [x] Add health checks

### Phase 5 - MLOps
- [x] DVC pipeline configured (dvc.yaml)
- [x] MLflow integration in training scripts
- [x] Prometheus configuration
- [x] Grafana dashboard
- [x] GitHub Actions workflow
- [x] Trivy security scanning
- [x] Model registry setup
- [x] Documentation

---

## 🎓 Next Steps

1. **Test locally**: `docker-compose up -d`
2. **Push to GitHub**: Trigger CI/CD pipeline
3. **Monitor**: Check Grafana dashboards
4. **Iterate**: Update models and redeploy
5. **Scale**: Add more replicas in production

---

**Author**: CallCenterAI Team  
**Date**: December 2025  
**Version**: 1.0.0
