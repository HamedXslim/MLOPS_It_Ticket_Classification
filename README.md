# 🎯 CallCenterAI - Complete MLOps Project

> Enterprise-grade AI system for intelligent ticket classification with full MLOps pipeline

[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Installation](#installation)
- [Usage](#usage)
- [Monitoring](#monitoring)
- [CI/CD](#cicd)
- [Documentation](#documentation)

---

## 🎯 Overview

CallCenterAI is a production-ready machine learning system that automatically classifies call center tickets into 8 categories with 84%+ accuracy. The project implements complete MLOps best practices including:

- 🤖 **Dual Model Architecture**: TF-IDF + SVM (fast) and DistilBERT (accurate)
- 🐳 **Containerization**: Docker + docker-compose for all services
- 📊 **Monitoring**: Prometheus + Grafana dashboards
- 🔄 **CI/CD**: GitHub Actions with security scanning
- 📈 **Experiment Tracking**: MLflow with model registry
- 🎯 **Data Versioning**: DVC pipeline

### Classification Categories

1. **Hardware** - Computer, printer, equipment issues
2. **Software** - Application bugs, installation
3. **Network** - Connectivity, VPN, WiFi
4. **Storage/Access** - File permissions, folder access
5. **Email** - Email client, delivery issues
6. **Security** - Password resets, account locks
7. **HR Support** - Payroll, benefits, policies
8. **Others** - Miscellaneous requests

---

## ✨ Features

### Core ML Features
- ✅ **TF-IDF + SVM Model**: 84.3% accuracy, 50ms inference
- ✅ **Transformer Model**: DistilBERT multilingual, 86%+ accuracy
- ✅ **Batch Predictions**: Process up to 100 tickets at once
- ✅ **Confidence Scores**: Calibrated probabilities for all predictions
- ✅ **Cross-validation**: 84.8% ± 0.31% F1-score

### MLOps Features
- ✅ **Microservices**: Agent-based routing architecture
- ✅ **API Gateway**: FastAPI with automatic documentation
- ✅ **Health Checks**: Built-in health endpoints for all services
- ✅ **Metrics**: Prometheus instrumentation on all endpoints
- ✅ **Dashboards**: Pre-built Grafana visualizations
- ✅ **Logging**: Structured logging with rotation
- ✅ **Testing**: 85%+ code coverage with pytest

### DevOps Features
- ✅ **Docker**: Multi-stage builds, layer caching
- ✅ **Orchestration**: docker-compose with 7 services
- ✅ **CI/CD**: 7-stage GitHub Actions pipeline
- ✅ **Security**: Trivy vulnerability scanning
- ✅ **Linting**: black, flake8, pylint, isort
- ✅ **DVC**: Data and model versioning

---

## 🚀 Quick Start

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- 8GB RAM minimum
- 20GB disk space

### 1-Click Deployment (PowerShell)

```powershell
# Clone repository
git clone https://github.com/HamedXslim/MLOPS_It_Ticket_Classification.git
cd MLOPS_It_Ticket_Classification

# Deploy everything
.\deploy.ps1
```

That's it! All services will start and health checks will run automatically.

### Manual Deployment

```bash
# Build services
docker-compose build

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| **Agent API** | http://localhost:8003/docs | Routing service (primary) |
| **Main API** | http://localhost:8000/docs | Core API |
| **TF-IDF Service** | http://localhost:8001/docs | Fast inference |
| **Transformer** | http://localhost:8002/docs | Accurate inference |
| **MLflow** | http://localhost:5000 | Experiment tracking |
| **Prometheus** | http://localhost:9090 | Metrics collection |
| **Grafana** | http://localhost:3000 | Dashboards (admin/admin) |

---

## 🏗️ Architecture

```
User/Client
     │
     ▼
┌────────────┐
│   Agent    │──── Routes to appropriate model
│   :8003    │
└─────┬──────┘
      │
      ├─────────────┬─────────────┐
      ▼             ▼             ▼
┌──────────┐  ┌──────────┐  ┌──────────┐
│  TF-IDF  │  │Transform.│  │   API    │
│  :8001   │  │  :8002   │  │  :8000   │
└──────────┘  └──────────┘  └────┬─────┘
                                  │
      ┌───────────────────────────┼────────────┐
      ▼                           ▼            ▼
┌──────────┐              ┌──────────┐  ┌──────────┐
│Prometh.  │─────────────▶│ Grafana  │  │  MLflow  │
│  :9090   │              │  :3000   │  │  :5000   │
└──────────┘              └──────────┘  └──────────┘
```

**For detailed diagrams**: See [ARCHITECTURE.md](ARCHITECTURE.md)

---

## 📦 Installation

### Option 1: Docker (Recommended)

```bash
# Clone and deploy
git clone <repo-url>
cd Mlops
docker-compose up -d
```

### Option 2: Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Prepare data
python src/training/prepare_data.py

# Train models
python src/training/train_tfidf_svm.py

# Start API
python api.py
```

---

## 💡 Usage

### 1. Single Prediction (Agent)

```python
import requests

response = requests.post("http://localhost:8003/predict", json={
    "text": "My computer won't start, screen is black",
    "model": "tfidf"  # or "transformer"
})

print(response.json())
# {
#   "text": "My computer won't start...",
#   "prediction": "Hardware",
#   "confidence": 0.89,
#   "model": "TF-IDF + SVM",
#   "timestamp": "2025-12-03T...",
#   "processing_time_ms": 45.2
# }
```

### 2. Batch Predictions

```python
response = requests.post("http://localhost:8000/predict/batch", json={
    "texts": [
        "Printer not working",
        "Need access to shared folder",
        "Forgot my password"
    ]
})

results = response.json()
print(f"Processed {results['total_processed']} tickets in {results['processing_time_ms']:.1f}ms")
```

### 3. PowerShell Examples

```powershell
# Single prediction
$body = @{
    text = "Help with payroll"
    model = "tfidf"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8003/predict" -Method Post -Body $body -ContentType "application/json"

# Health check
Invoke-RestMethod -Uri "http://localhost:8000/health"

# Get available classes
Invoke-RestMethod -Uri "http://localhost:8000/classes"

# Model info
Invoke-RestMethod -Uri "http://localhost:8000/model/info"
```

### 4. Interactive CLI

```bash
# Quick test with predefined samples
python quick_test.py

# Interactive mode (type your own)
python interactive_test.py

# API testing
python test_api.py
```

---

## 📊 Monitoring

### Prometheus Metrics

Access at: http://localhost:8000/metrics

**Key Metrics:**
- `api_requests_total{method, endpoint, status}` - Request counter
- `api_request_latency_seconds{endpoint}` - Latency histogram
- `predictions_total{model, predicted_class}` - Predictions by category
- `prediction_confidence{model}` - Confidence distribution
- `api_errors_total{endpoint, error_type}` - Error tracking
- `model_loaded{model}` - Model status (1=loaded, 0=not loaded)

### Grafana Dashboard

**Access**: http://localhost:3000 (admin/admin)

**Pre-configured Panels:**
1. Request Rate (req/s)
2. Latency Percentiles (p50, p95, p99)
3. Predictions by Class
4. Error Rate
5. Confidence Distribution Heatmap
6. Model Load Status
7. Success Rate Gauge
8. Endpoint Distribution Pie Chart
9. Average Latency Table

**Custom Queries:**
```promql
# Success rate percentage
(sum(rate(api_requests_total{status="success"}[5m])) 
/ sum(rate(api_requests_total[5m]))) * 100

# 95th percentile latency
histogram_quantile(0.95, rate(api_request_latency_seconds_bucket[5m]))
```

### MLflow Tracking

**Access**: http://localhost:5000

- View experiment runs
- Compare model metrics
- Download artifacts
- Register models to Production/Staging

---

## 🔄 CI/CD

### GitHub Actions Pipeline

**Location**: `.github/workflows/mlops-pipeline.yml`

**7 Stages:**

1. **Lint & Code Quality**
   - black, isort, flake8, pylint
   - Enforces code standards

2. **Unit Tests**
   - pytest with coverage
   - Upload to Codecov

3. **Build Docker Images**
   - Build 4 services in parallel
   - Push to GitHub Container Registry
   - Layer caching for speed

4. **Security Scan**
   - Trivy vulnerability scanner
   - Upload SARIF to GitHub Security

5. **Train Models (DVC)**
   - Pull data with DVC
   - Run `dvc repro`
   - Push outputs to remote

6. **Deploy to Production**
   - docker-compose deployment
   - Health checks
   - Rollback on failure

7. **MLflow Model Registry**
   - Find best run
   - Register to Production stage

### Trigger Workflow

```bash
# Automatic on push to main
git push origin main

# Manual trigger
# GitHub → Actions → MLOps CI/CD Pipeline → Run workflow
```

### Required Secrets

Add in GitHub → Settings → Secrets:

- `MLFLOW_TRACKING_URI`
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `SLACK_WEBHOOK` (optional)

---

## 📚 Documentation

### Core Documents

- **[PHASE4_5_GUIDE.md](PHASE4_5_GUIDE.md)** - Complete setup guide
- **[PHASE4_5_SUMMARY.md](PHASE4_5_SUMMARY.md)** - Implementation summary
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System diagrams
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Command cheat sheet
- **[API_USAGE_GUIDE.md](API_USAGE_GUIDE.md)** - API documentation
- **[PROFESSOR_PROGRESS_REPORT.md](PROFESSOR_PROGRESS_REPORT.md)** - Technical report

### API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Development

```bash
# Run tests
pytest tests/ -v --cov=src

# Lint code
black src/ tests/
flake8 src/ tests/ --max-line-length=120
pylint src/ --fail-under=7.0

# Format imports
isort src/ tests/

# Run DVC pipeline
dvc repro

# View pipeline DAG
dvc dag
```

---

## 🗂️ Project Structure

```
CallCenterAI/
├── src/
│   ├── models/          # Model implementations
│   ├── training/        # Training scripts
│   ├── agent/          # Agent service
│   └── utils/          # Utilities
├── docker/             # Dockerfiles
├── monitoring/         # Prometheus + Grafana configs
├── .github/workflows/  # CI/CD pipeline
├── artifacts/          # Trained models
├── data/              # Training data
├── tests/             # Unit tests
├── docker-compose.yml  # Orchestration
├── dvc.yaml           # DVC pipeline
├── api.py             # Main API
└── deploy.ps1         # Deployment script
```

---

## 🎓 Academic Context

**Project**: CallCenterAI MLOps Implementation  
**Phases Completed**: 1-5  
**Technologies**: Python, FastAPI, Docker, Prometheus, Grafana, MLflow, DVC, GitHub Actions

**Key Achievements:**
- ✅ 84.3% model accuracy on 47,837 tickets
- ✅ Complete microservices architecture
- ✅ Production-ready monitoring
- ✅ CI/CD with security scanning
- ✅ Experiment tracking and versioning

**For Professor Demo:**
1. Run `.\deploy.ps1`
2. Open http://localhost:3000 (Grafana)
3. Test prediction via PowerShell
4. Show CI/CD pipeline in `.github/workflows/`
5. Demonstrate MLflow at http://localhost:5000

---

## 🐛 Troubleshooting

### Common Issues

**Port already in use:**
```powershell
netstat -ano | findstr ":8000"
taskkill /PID <pid> /F
```

**Docker build fails:**
```bash
docker-compose build --no-cache
```

**Service won't start:**
```bash
docker-compose logs -f service-name
docker-compose restart service-name
```

**Metrics not showing:**
```bash
# Check Prometheus targets
curl http://localhost:9090/targets

# Check metrics endpoint
curl http://localhost:8000/metrics
```

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

**Code Standards:**
- Black formatting (line length 120)
- Type hints for functions
- Docstrings for classes/methods
- Unit tests for new features
- Coverage > 80%

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **scikit-learn** for TF-IDF and SVM
- **Hugging Face** for DistilBERT
- **FastAPI** for API framework
- **Prometheus** & **Grafana** for monitoring
- **MLflow** for experiment tracking
- **DVC** for data versioning

---

## 📞 Support

- **Documentation**: See docs/ folder
- **Issues**: GitHub Issues
- **Questions**: GitHub Discussions

---

## 🎯 Roadmap

- [ ] Add A/B testing framework
- [ ] Implement data drift detection
- [ ] Add model explainability (SHAP)
- [ ] Kubernetes deployment configs
- [ ] Multi-language support
- [ ] Real-time retraining pipeline

---

**Built with ❤️ for MLOps excellence**

**Version**: 2.0.0  
**Last Updated**: December 2025
