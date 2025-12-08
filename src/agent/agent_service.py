#!/usr/bin/env python3
"""
Agent Service for CallCenterAI
Routes predictions to appropriate model service
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal, Dict, Any
from datetime import datetime
import requests
import time
import os

from prometheus_client import Counter, Histogram, make_asgi_app

# Prometheus metrics
REQUEST_COUNT = Counter('agent_requests_total', 'Total requests', ['model', 'status'])
REQUEST_LATENCY = Histogram('agent_request_latency_seconds', 'Request latency', ['model'])
ROUTING_ERRORS = Counter('agent_routing_errors_total', 'Routing errors', ['model', 'error_type'])

app = FastAPI(
    title="CallCenterAI Agent",
    description="Intelligent routing agent for CallCenterAI models",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

class PredictionRequest(BaseModel):
    text: str = Field(..., description="Ticket text to classify", min_length=1, max_length=5000)
    model: Literal["tfidf", "transformer"] = Field("tfidf", description="Model to use for prediction")

class PredictionResponse(BaseModel):
    text: str
    prediction: str
    confidence: float
    model: str
    timestamp: str
    processing_time_ms: float

class HealthCheck(BaseModel):
    status: str
    service: str
    timestamp: str
    version: str

# Service URLs
TFIDF_URL = os.getenv("TFIDF_SERVICE_URL", "http://tfidf-service:8001")
TRANSFORMER_URL = os.getenv("TRANSFORMER_SERVICE_URL", "http://transformer-service:8002")

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "CallCenterAI Agent Service",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint"""
    return HealthCheck(
        status="healthy",
        service="agent",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )

@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """
    Route prediction request to appropriate model
    
    - **text**: Ticket text to classify
    - **model**: Model to use ("tfidf" or "transformer")
    
    Returns prediction with routing information
    """
    start_time = time.time()
    
    # Determine service URL
    if request.model == "tfidf":
        service_url = f"{TFIDF_URL}/predict"
    elif request.model == "transformer":
        service_url = f"{TRANSFORMER_URL}/predict"
    else:
        raise HTTPException(status_code=400, detail=f"Unknown model: {request.model}")
    
    try:
        # Make request to model service
        response = requests.post(
            service_url,
            json={"text": request.text},
            timeout=30
        )
        response.raise_for_status()
        result = response.json()
        
        # Calculate metrics
        latency = time.time() - start_time
        REQUEST_COUNT.labels(model=request.model, status="success").inc()
        REQUEST_LATENCY.labels(model=request.model).observe(latency)
        
        # Add routing info
        result['processing_time_ms'] = latency * 1000
        result['timestamp'] = datetime.now().isoformat()
        
        return PredictionResponse(**result)
        
    except requests.exceptions.RequestException as e:
        REQUEST_COUNT.labels(model=request.model, status="error").inc()
        ROUTING_ERRORS.labels(model=request.model, error_type=type(e).__name__).inc()
        raise HTTPException(
            status_code=503,
            detail=f"Error communicating with {request.model} service: {str(e)}"
        )
    except Exception as e:
        REQUEST_COUNT.labels(model=request.model, status="error").inc()
        ROUTING_ERRORS.labels(model=request.model, error_type=type(e).__name__).inc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/services")
async def get_services():
    """Get available model services and their status"""
    services = {
        "tfidf": {"url": TFIDF_URL, "status": "unknown"},
        "transformer": {"url": TRANSFORMER_URL, "status": "unknown"}
    }
    
    # Check service health
    for name, info in services.items():
        try:
            response = requests.get(f"{info['url']}/health", timeout=5)
            if response.status_code == 200:
                services[name]["status"] = "healthy"
            else:
                services[name]["status"] = "unhealthy"
        except:
            services[name]["status"] = "unavailable"
    
    return services

# Mount Prometheus metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
