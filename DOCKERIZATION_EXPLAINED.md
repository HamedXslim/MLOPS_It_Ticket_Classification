# 🐳 Dockerization Explained - CallCenterAI

## 📋 Overview

This document explains the complete Docker containerization of CallCenterAI, including the role of every Docker-related file and how they work together.

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                      Docker Environment                         │
│                                                                 │
│  ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐       │
│  │ Agent   │   │ TF-IDF  │   │Transform│   │   API   │       │
│  │ :8003   │──▶│ :8001   │   │ :8002   │   │ :8000   │       │
│  └────┬────┘   └─────────┘   └─────────┘   └────┬────┘       │
│       │                                           │             │
│  ┌────▼────────────────────────────────────────┬─▼──────┐     │
│  │ Prometheus :9090 │ MLflow :5000 │ Grafana :3000 │     │
│  └─────────────────────────────────────────────────────┘     │
│                                                                 │
│  Network: callcenterai-network (bridge)                        │
│  Volumes: artifacts/, mlruns/, data/, prometheus-data,         │
│           grafana-data                                         │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 File Structure

```
Mlops/
├── docker/                          # Dockerfiles directory
│   ├── Dockerfile.api              # Main API service
│   ├── Dockerfile.tfidf            # TF-IDF inference service
│   ├── Dockerfile.transformer      # Transformer inference service
│   └── Dockerfile.agent            # Routing agent service
│
├── docker-compose.yml              # Orchestration file
├── .dockerignore                   # Build exclusions
├── deploy.ps1                      # Deployment automation
└── requirements.txt                # Python dependencies
```

---

## 🔧 File-by-File Explanation

### 1. `docker/Dockerfile.api` - Main API Service

**Purpose**: Containerizes the main FastAPI application with Prometheus metrics

**What it does**:
```dockerfile
FROM python:3.11-slim              # Base image: Python 3.11
WORKDIR /app                       # Set working directory

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential curl git

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directories
RUN mkdir -p artifacts/models logs data/processed

EXPOSE 8000                        # Expose port 8000

# Health check (curl every 30s)
HEALTHCHECK --interval=30s --timeout=10s \
    CMD curl -f http://localhost:8000/health || exit 1

# Start uvicorn with 2 workers
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
```

**Key Features**:
- ✅ Installs all dependencies from `requirements.txt`
- ✅ Copies entire application code
- ✅ Creates necessary directories
- ✅ Health check endpoint monitoring
- ✅ 2 worker processes for better performance
- ✅ Exposes port 8000 for external access

**Used for**: Main API endpoints, predictions, model loading

---

### 2. `docker/Dockerfile.tfidf` - TF-IDF Service

**Purpose**: Lightweight container for fast TF-IDF + SVM inference

**What it does**:
```dockerfile
FROM python:3.11-slim              # Lightweight base image
WORKDIR /app

# Install minimal dependencies (no PyTorch)
RUN pip install scikit-learn pandas numpy joblib fastapi uvicorn pyyaml mlflow

# Copy only necessary files
COPY src/ ./src/
COPY configs/ ./configs/
COPY artifacts/models/tfidf_svm/ ./artifacts/models/tfidf_svm/

# Create service script inline
RUN echo '#!/usr/bin/env python3\n\
import sys\n\
sys.path.append("/app")\n\
from api import app\n\
import uvicorn\n\
uvicorn.run(app, host="0.0.0.0", port=8001, workers=1)\n\
' > run_tfidf_service.py

EXPOSE 8001                        # Different port (8001)
CMD ["python", "run_tfidf_service.py"]
```

**Key Features**:
- ✅ Minimal dependencies (no transformers/torch)
- ✅ Fast startup (~10 seconds)
- ✅ Small image size (~500MB)
- ✅ Only includes TF-IDF model artifacts
- ✅ Single worker (sufficient for inference)

**Used for**: Fast predictions using TF-IDF + SVM model

---

### 3. `docker/Dockerfile.transformer` - Transformer Service

**Purpose**: Container for DistilBERT transformer model inference

**What it does**:
```dockerfile
FROM python:3.11-slim
WORKDIR /app

# Install PyTorch and transformers
RUN pip install torch transformers scikit-learn pandas numpy \
    joblib fastapi uvicorn pyyaml mlflow accelerate

# Copy code and transformer model
COPY src/ ./src/
COPY configs/ ./configs/
COPY artifacts/models/transformer/ ./artifacts/models/transformer/

# Create service script
RUN echo '#!/usr/bin/env python3\n\
# ... (similar to tfidf but port 8002)
' > run_transformer_service.py

EXPOSE 8002                        # Port 8002
CMD ["python", "run_transformer_service.py"]
```

**Key Features**:
- ✅ Includes PyTorch and transformers
- ✅ Larger image (~2GB) due to ML libraries
- ✅ Slower startup (~60 seconds)
- ✅ Higher accuracy than TF-IDF
- ✅ GPU support (if available)

**Used for**: High-accuracy predictions using DistilBERT

---

### 4. `docker/Dockerfile.agent` - Routing Agent

**Purpose**: Intelligent routing service that directs requests to appropriate models

**What it does**:
```dockerfile
FROM python:3.11-slim
WORKDIR /app

RUN pip install fastapi uvicorn requests pandas pyyaml prometheus-client

COPY src/agent/ ./src/agent/
COPY configs/ ./configs/

# Create agent service inline
RUN echo '#!/usr/bin/env python3\n\
from fastapi import FastAPI\n\
from prometheus_client import Counter, Histogram, make_asgi_app\n\
# ... (routes requests to tfidf-service:8001 or transformer-service:8002)
' > agent_service.py

EXPOSE 8003
CMD ["python", "agent_service.py"]
```

**Key Features**:
- ✅ Minimal dependencies (no ML libraries)
- ✅ Very fast startup (~5 seconds)
- ✅ Routes based on `model` parameter
- ✅ Tracks routing metrics
- ✅ Health checks for downstream services

**Used for**: Primary entry point for predictions, routes to TF-IDF or Transformer

---

### 5. `docker-compose.yml` - Orchestration

**Purpose**: Defines and orchestrates all 7 services together

**Structure**:
```yaml
version: '3.8'

services:
  # Service 1: Agent
  agent:
    build:
      context: .
      dockerfile: docker/Dockerfile.agent
    ports:
      - "8003:8003"                 # External:Internal port mapping
    networks:
      - mlops-network               # Connect to shared network
    depends_on:                     # Wait for these services first
      - tfidf-service
      - transformer-service
    environment:
      - TFIDF_SERVICE_URL=http://tfidf-service:8001
      - TRANSFORMER_SERVICE_URL=http://transformer-service:8002
    restart: unless-stopped         # Auto-restart on failure
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8003/health"]

  # Service 2: TF-IDF
  tfidf-service:
    build:
      context: .
      dockerfile: docker/Dockerfile.tfidf
    ports:
      - "8001:8001"
    volumes:                        # Mount host directories
      - ./artifacts:/app/artifacts  # Model persistence
      - ./configs:/app/configs
      - ./data:/app/data
    environment:
      - MODEL_TYPE=tfidf_svm
      - MODEL_PATH=/app/artifacts/models/tfidf_svm/model.pkl

  # Service 3: Transformer
  transformer-service:
    build:
      context: .
      dockerfile: docker/Dockerfile.transformer
    ports:
      - "8002:8002"
    volumes:
      - ./artifacts:/app/artifacts
      - ./configs:/app/configs
    deploy:
      resources:
        limits:
          memory: 4G              # Memory limit for transformer

  # Service 4: API
  api:
    build:
      context: .
      dockerfile: docker/Dockerfile.api
    ports:
      - "8000:8000"
    volumes:
      - ./artifacts:/app/artifacts
      - ./logs:/app/logs
    environment:
      - MLFLOW_TRACKING_URI=http://mlflow:5000
    depends_on:
      - mlflow

  # Service 5: MLflow
  mlflow:
    image: ghcr.io/mlflow/mlflow:v2.9.2  # Pre-built image
    ports:
      - "5000:5000"
    volumes:
      - ./mlruns:/mlflow/mlruns
      - ./artifacts:/mlflow/artifacts
    command: >
      mlflow server
      --backend-store-uri sqlite:///mlflow/mlruns.db
      --host 0.0.0.0

  # Service 6: Prometheus
  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'

  # Service 7: Grafana
  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    volumes:
      - grafana-data:/var/lib/grafana
      - ./monitoring/grafana/provisioning:/etc/grafana/provisioning
    environment:
      - GF_SECURITY_ADMIN_USER=admin
      - GF_SECURITY_ADMIN_PASSWORD=admin

networks:
  mlops-network:
    driver: bridge                # Bridge network for inter-service communication

volumes:
  prometheus-data:                # Named volumes for persistence
  grafana-data:
```

**Key Concepts**:

**1. Services**: 7 containers working together
- Custom services (agent, tfidf, transformer, api): Built from our Dockerfiles
- Pre-built services (mlflow, prometheus, grafana): Use official images

**2. Networks**: `mlops-network`
- All services on same network
- Internal DNS: services can reach each other by name (e.g., `http://tfidf-service:8001`)
- Isolated from host network

**3. Volumes**:
- **Bind mounts** (`./artifacts:/app/artifacts`): Host directory → Container
- **Named volumes** (`prometheus-data`): Docker-managed persistent storage

**4. Ports**:
- Format: `"HOST:CONTAINER"`
- Example: `"8003:8003"` → http://localhost:8003 reaches agent:8003

**5. Dependencies**: `depends_on`
- Controls startup order
- Agent waits for TF-IDF and Transformer
- API waits for MLflow

**6. Health Checks**:
- Monitor service health
- Auto-restart if failing
- Used by orchestration

---

### 6. `.dockerignore` - Build Exclusions

**Purpose**: Tells Docker which files to **NOT** copy during build

**Content**:
```
__pycache__/          # Python cache
*.pyc, *.log          # Compiled/log files
.git/                 # Git repository
*.csv, *.pkl          # Large data files (use volumes instead)
mlruns/               # MLflow data (mount as volume)
logs/                 # Logs (mount as volume)
.vscode/, .idea/      # IDE files
docs/, *.md           # Documentation
docker-compose.yml    # Docker files
.github/              # CI/CD configs
```

**Why it matters**:
- ✅ Smaller image size (excludes unnecessary files)
- ✅ Faster builds (less data to copy)
- ✅ Security (doesn't copy sensitive files)
- ✅ Clean containers (only production code)

**Example**: Without `.dockerignore`, entire `.git/` folder (~100MB) would be copied into each image!

---

### 7. `deploy.ps1` - Deployment Automation

**Purpose**: PowerShell script to automate the entire deployment process

**What it does** (step-by-step):

```powershell
# Step 1: Check Docker is running
docker ps | Out-Null

# Step 2: Check if ports are available
$ports = @(8000, 8001, 8002, 8003, 5000, 9090, 3000)
foreach ($port in $ports) {
    # Warn if port is in use
}

# Step 3: Build all Docker images
docker-compose build

# Step 4: Start all services
docker-compose up -d

# Step 5: Wait for initialization
Start-Sleep -Seconds 30

# Step 6: Health check all services
Invoke-RestMethod -Uri "http://localhost:8003/health"  # Agent
Invoke-RestMethod -Uri "http://localhost:8000/health"  # API
Invoke-RestMethod -Uri "http://localhost:5000/health"  # MLflow

# Step 7: Test prediction
$body = @{text = "My computer won't start"; model = "tfidf"} | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8003/predict" -Method Post -Body $body

# Step 8: Display service URLs
Write-Host "Agent:      http://localhost:8003/docs"
Write-Host "API:        http://localhost:8000/docs"
Write-Host "Grafana:    http://localhost:3000"
Write-Host "Prometheus: http://localhost:9090"
Write-Host "MLflow:     http://localhost:5000"
```

**Why use it**:
- ✅ One-command deployment
- ✅ Automatic validation
- ✅ Color-coded output
- ✅ Error handling
- ✅ Service URLs displayed

---

## 🔄 How Services Communicate

### Request Flow Example

```
1. User sends request
   │
   ├─▶ http://localhost:8003/predict (Agent exposed port)
   │
2. Agent receives request
   │
   ├─▶ Checks "model" parameter (tfidf or transformer)
   │
3. Agent routes internally
   │
   ├─▶ http://tfidf-service:8001/predict (internal DNS)
   │   └─ (NOT localhost! Uses service name)
   │
4. TF-IDF service responds
   │
   ├─▶ Loads model from /app/artifacts/models/tfidf_svm/model.pkl
   ├─▶ Makes prediction
   └─▶ Returns JSON response
   │
5. Agent forwards response
   │
   └─▶ Adds routing metadata
       └─▶ Returns to user
```

### Internal vs External Access

**External (from host machine)**:
```
http://localhost:8003    → Agent
http://localhost:8000    → API
http://localhost:5000    → MLflow
```

**Internal (between containers)**:
```
http://agent:8003                 → Agent
http://tfidf-service:8001        → TF-IDF
http://transformer-service:8002  → Transformer
http://mlflow:5000               → MLflow
http://prometheus:9090           → Prometheus
```

**Key Point**: Services use **service names** (defined in docker-compose.yml), not `localhost`!

---

## 📊 Volume Mounts Explained

### Bind Mounts (Host ↔ Container)

```yaml
volumes:
  - ./artifacts:/app/artifacts        # Models persist on host
  - ./configs:/app/configs            # Config changes reflect immediately
  - ./data:/app/data                  # Data accessible to all services
  - ./logs:/app/logs                  # Logs saved to host
```

**Why**:
- ✅ Models trained outside Docker are accessible inside
- ✅ Changes to configs don't require rebuild
- ✅ Logs can be viewed/archived on host
- ✅ Data persists even if container is deleted

### Named Volumes (Docker-Managed)

```yaml
volumes:
  prometheus-data:                    # Prometheus time-series data
  grafana-data:                       # Grafana dashboards and settings
```

**Why**:
- ✅ Docker manages storage location
- ✅ Better performance than bind mounts
- ✅ Survives container deletion
- ✅ Can be backed up with `docker volume`

---

## 🎯 Common Docker Commands

### Building
```bash
docker-compose build                    # Build all services
docker-compose build api                # Build only API service
docker-compose build --no-cache        # Build without using cache
```

### Starting/Stopping
```bash
docker-compose up -d                   # Start all (detached mode)
docker-compose up agent tfidf-service  # Start specific services
docker-compose down                    # Stop and remove containers
docker-compose stop                    # Stop without removing
docker-compose restart api             # Restart specific service
```

### Monitoring
```bash
docker-compose ps                      # List running services
docker-compose logs -f                 # Follow all logs
docker-compose logs -f api             # Follow API logs only
docker-compose top                     # Show running processes
docker stats                           # CPU/Memory usage
```

### Debugging
```bash
docker-compose exec api bash           # Enter API container shell
docker-compose exec api python quick_test.py  # Run command in container
docker inspect callcenterai-api        # Detailed container info
docker network inspect callcenterai-network   # Network details
```

### Cleanup
```bash
docker-compose down -v                 # Remove containers and volumes
docker system prune -a                 # Remove all unused images
docker volume prune                    # Remove unused volumes
```

---

## 🔍 Troubleshooting Docker Issues

### Issue 1: Port Already in Use
```powershell
# Problem: Port 8000 is already occupied
# Solution:
netstat -ano | findstr ":8000"         # Find process ID
taskkill /PID <pid> /F                 # Kill process
docker-compose up -d                   # Restart
```

### Issue 2: Service Won't Start
```bash
# Check logs
docker-compose logs -f service-name

# Common causes:
# - Model file not found → Check volumes
# - Dependency not installed → Rebuild image
# - Port conflict → Change port in docker-compose.yml
```

### Issue 3: Changes Not Reflected
```bash
# If code changes don't appear:
docker-compose down
docker-compose build --no-cache        # Force rebuild
docker-compose up -d
```

### Issue 4: Out of Memory
```yaml
# Add resource limits in docker-compose.yml:
deploy:
  resources:
    limits:
      memory: 2G
      cpus: '1.0'
```

### Issue 5: Volume Permission Errors
```bash
# On Linux/Mac, fix permissions:
chmod -R 755 artifacts/
chmod -R 755 data/

# On Windows: Run Docker Desktop as Administrator
```

---

## 📈 Resource Usage

### Typical Docker Resource Consumption

| Service | Image Size | RAM Usage | CPU Usage | Startup Time |
|---------|-----------|-----------|-----------|--------------|
| Agent | ~300 MB | 100 MB | 5% | 5s |
| TF-IDF | ~500 MB | 200 MB | 10% | 10s |
| Transformer | ~2 GB | 1 GB | 20% | 60s |
| API | ~800 MB | 300 MB | 10% | 20s |
| MLflow | ~400 MB | 200 MB | 5% | 15s |
| Prometheus | ~200 MB | 150 MB | 5% | 10s |
| Grafana | ~300 MB | 100 MB | 5% | 10s |
| **TOTAL** | **~5 GB** | **~2 GB** | **60%** | **60s** |

**Minimum Requirements**: 8GB RAM, 20GB disk, 4 CPU cores

---

## ✅ Validation Checklist

After running `deploy.ps1`, verify:

- [ ] All 7 services running: `docker-compose ps`
- [ ] Health checks passing: `docker ps` (healthy status)
- [ ] Agent accessible: http://localhost:8003/docs
- [ ] API accessible: http://localhost:8000/docs
- [ ] Prediction works: Test via PowerShell
- [ ] Grafana loads: http://localhost:3000
- [ ] Prometheus scraping: http://localhost:9090/targets
- [ ] MLflow accessible: http://localhost:5000

---

## 🎓 Summary

### What Was Dockerized?

**4 Custom Services**:
1. **Agent** - Routes requests (port 8003)
2. **TF-IDF** - Fast inference (port 8001)
3. **Transformer** - Accurate inference (port 8002)
4. **API** - Main service (port 8000)

**3 Standard Services**:
5. **MLflow** - Experiment tracking (port 5000)
6. **Prometheus** - Metrics (port 9090)
7. **Grafana** - Dashboards (port 3000)

### Key Benefits of This Dockerization

✅ **Isolation**: Each service runs independently  
✅ **Portability**: Works on any machine with Docker  
✅ **Scalability**: Easy to add more replicas  
✅ **Consistency**: Same environment everywhere  
✅ **Easy Deployment**: One command (`deploy.ps1`)  
✅ **Monitoring**: Built-in health checks  
✅ **Persistence**: Data survives container restarts  
✅ **Networking**: Services communicate seamlessly  

---

**Total Files**: 7 Docker-related files  
**Total Services**: 7 containers  
**Network**: 1 bridge network  
**Volumes**: 2 named + 4 bind mounts  
**Ports Exposed**: 7 (8000-8003, 5000, 9090, 3000)

**Status**: ✅ Production-ready containerized MLOps system
