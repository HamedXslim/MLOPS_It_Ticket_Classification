# CallCenterAI MLOps Architecture

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         CallCenterAI MLOps Stack                        │
└─────────────────────────────────────────────────────────────────────────┘

                              ┌──────────────┐
                              │   Clients    │
                              │ (Web/Mobile) │
                              └──────┬───────┘
                                     │
                              ┌──────▼───────┐
                              │  Load        │
                              │  Balancer    │
                              └──────┬───────┘
                                     │
         ┌───────────────────────────┼───────────────────────────┐
         │                           │                           │
    ┌────▼─────┐              ┌─────▼──────┐           ┌───────▼──────┐
    │  Agent   │              │    API     │           │   Web UI     │
    │  :8003   │              │   :8000    │           │   :8001      │
    └────┬─────┘              └─────┬──────┘           └──────────────┘
         │                           │
         │     ┌─────────────────────┴─────────────────────┐
         │     │                                           │
    ┌────▼─────▼────┐                           ┌─────────▼─────────┐
    │  TF-IDF SVM   │                           │  Transformer      │
    │   Service     │                           │    Service        │
    │    :8001      │                           │     :8002         │
    └───────────────┘                           └───────────────────┘

                    ┌────────────────────────────┐
                    │     Monitoring Layer       │
                    └────────────────────────────┘

    ┌───────────────┐         ┌────────────────┐        ┌─────────────┐
    │  Prometheus   │────────▶│    Grafana     │        │   MLflow    │
    │    :9090      │         │     :3000      │        │    :5000    │
    │  (Metrics)    │         │  (Dashboards)  │        │  (Tracking) │
    └───────────────┘         └────────────────┘        └─────────────┘

                    ┌────────────────────────────┐
                    │     Storage Layer          │
                    └────────────────────────────┘

    ┌───────────────┐         ┌────────────────┐        ┌─────────────┐
    │   Artifacts   │         │   DVC Remote   │        │   Postgres  │
    │   (Models)    │         │   (S3/Azure)   │        │  (MLflow)   │
    └───────────────┘         └────────────────┘        └─────────────┘
```

## Data Flow Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                          Prediction Flow                             │
└──────────────────────────────────────────────────────────────────────┘

1. Request Arrives
   │
   ├─▶ Agent Service (Port 8003)
   │   ├─ Parse request
   │   ├─ Route to model (tfidf/transformer)
   │   └─ Track metrics
   │
   ├─▶ Model Service (8001 or 8002)
   │   ├─ Load model
   │   ├─ Preprocess text
   │   ├─ Make prediction
   │   └─ Return result
   │
   ├─▶ Prometheus (Port 9090)
   │   └─ Record metrics:
   │       ├─ Request count
   │       ├─ Latency
   │       ├─ Confidence
   │       └─ Errors
   │
   └─▶ Response to Client
       └─ JSON: {prediction, confidence, timestamp}


┌──────────────────────────────────────────────────────────────────────┐
│                         Training Pipeline                            │
└──────────────────────────────────────────────────────────────────────┘

1. Data Preparation (DVC)
   │
   ├─▶ Load raw CSV
   ├─▶ Clean & preprocess
   ├─▶ Split: train/val/test (70/10/20)
   └─▶ Save processed data
   │
2. Model Training
   │
   ├─▶ TF-IDF + SVM
   │   ├─ Vectorize text (10k features)
   │   ├─ Train LinearSVC
   │   ├─ Calibrate probabilities
   │   └─ Save model.pkl
   │
   ├─▶ Transformer
   │   ├─ Load DistilBERT
   │   ├─ Fine-tune on data
   │   ├─ Train 3 epochs
   │   └─ Save checkpoint
   │
3. MLflow Tracking
   │
   ├─▶ Log parameters
   ├─▶ Log metrics (accuracy, F1)
   ├─▶ Log artifacts (model, plots)
   └─▶ Register to Model Registry
   │
4. Evaluation
   │
   ├─▶ Test on holdout set
   ├─▶ Generate confusion matrix
   ├─▶ Compare models
   └─▶ Select best model
```

## CI/CD Pipeline Flow

```
┌──────────────────────────────────────────────────────────────────────┐
│                      GitHub Actions Pipeline                         │
└──────────────────────────────────────────────────────────────────────┘

Git Push
   │
   ├─▶ Stage 1: Lint & Format
   │   ├─ black --check
   │   ├─ isort --check
   │   ├─ flake8
   │   └─ pylint
   │
   ├─▶ Stage 2: Test
   │   ├─ pytest (unit tests)
   │   ├─ Generate coverage
   │   └─ Upload to Codecov
   │
   ├─▶ Stage 3: Build Images
   │   ├─ docker build agent
   │   ├─ docker build tfidf
   │   ├─ docker build transformer
   │   ├─ docker build api
   │   └─ Push to GitHub Registry
   │
   ├─▶ Stage 4: Security Scan
   │   ├─ Trivy vulnerability scan
   │   └─ Upload SARIF to GitHub
   │
   ├─▶ Stage 5: Train Models
   │   ├─ dvc pull
   │   ├─ dvc repro
   │   └─ dvc push
   │
   ├─▶ Stage 6: Deploy
   │   ├─ docker-compose pull
   │   ├─ docker-compose up -d
   │   └─ Health checks
   │
   └─▶ Stage 7: Register Model
       ├─ Find best run
       ├─ Register to MLflow
       └─ Transition to Production

Success ✅ → Slack Notification
```

## Network Architecture

```
Docker Network: callcenterai-network (bridge)

┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  agent:8003 ──────┐                                        │
│                   │                                         │
│  tfidf-service:8001 ─┼─── Internal DNS Resolution         │
│                   │                                         │
│  transformer-service:8002 ┘                                │
│                                                             │
│  api:8000 ────────┬─── Exposes /metrics                   │
│                   │                                         │
│  prometheus:9090 ─┴─── Scrapes all services              │
│                   │                                         │
│  grafana:3000 ────┘                                        │
│                                                             │
│  mlflow:5000 ─────────── Tracks experiments               │
│                                                             │
└─────────────────────────────────────────────────────────────┘

Volumes:
  - ./artifacts     → Persistent model storage
  - ./mlruns        → MLflow tracking data
  - ./data          → Training data
  - prometheus-data → Metrics storage
  - grafana-data    → Dashboard configs
```

## Monitoring Dashboard Layout

```
┌─────────────────────────────────────────────────────────────┐
│         CallCenterAI - API Performance Dashboard            │
└─────────────────────────────────────────────────────────────┘

┌────────────────────────┬────────────────────────────────────┐
│  Request Rate          │  Request Latency                   │
│  (requests/sec)        │  (p50, p95, p99)                   │
│  📈 Line Graph         │  📈 Line Graph                     │
└────────────────────────┴────────────────────────────────────┘

┌────────────────────────┬────────────────────────────────────┐
│  Predictions by Class  │  Error Rate                        │
│  📊 Bar Chart          │  📉 Line Graph                     │
└────────────────────────┴────────────────────────────────────┘

┌────────────────────────┬─────────────┬──────────────────────┐
│  Confidence Distrib.   │  Model      │   Success Rate       │
│  🌡️  Heatmap           │  Status     │   ⭕ Gauge           │
└────────────────────────┴─────────────┴──────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│  Average Latency by Endpoint (Table)                         │
│  /predict:       45.2ms                                       │
│  /predict/batch: 123.7ms                                     │
│  /health:        2.1ms                                        │
└──────────────────────────────────────────────────────────────┘
```

## Storage Structure

```
CallCenterAI/
├── artifacts/
│   ├── models/
│   │   ├── tfidf_svm/
│   │   │   ├── model.pkl          (Trained TF-IDF model)
│   │   │   └── metadata.json
│   │   └── transformer/
│   │       ├── config.json
│   │       └── pytorch_model.bin
│   ├── metrics/
│   │   ├── tfidf_svm_metrics.json
│   │   └── transformer_metrics.json
│   └── plots/
│       ├── confusion_matrix.png
│       └── training_curves.png
│
├── mlruns/
│   ├── 0/ (Default experiment)
│   ├── 1/ (TF-IDF experiment)
│   └── 2/ (Transformer experiment)
│
├── data/
│   ├── processed/
│   │   ├── train.csv
│   │   ├── val.csv
│   │   └── test.csv
│   └── label_mapping.json
│
└── logs/
    ├── training.log
    └── api.log
```

---

**Legend:**
- 📈 Line Graph
- 📊 Bar Chart  
- 📉 Area Chart
- 🌡️ Heatmap
- ⭕ Gauge
- ✅ Success
- ❌ Failure
