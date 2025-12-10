#!/usr/bin/env python3
"""
CallCenterAI FastAPI Application
RESTful API for ticket classification predictions
"""

import os
import sys
import pandas as pd
import json
import joblib
import time
from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import uvicorn

# Prometheus metrics
from prometheus_client import Counter, Histogram, Gauge, make_asgi_app

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.utils.config_utils import load_config

# Define Prometheus metrics
REQUEST_COUNT = Counter('api_requests_total', 'Total API requests', ['method', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('api_request_latency_seconds', 'Request latency in seconds', ['endpoint'])
PREDICTION_COUNT = Counter('predictions_total', 'Total predictions made', ['model', 'predicted_class'])
PREDICTION_CONFIDENCE = Histogram('prediction_confidence', 'Prediction confidence scores', ['model'])
MODEL_LOAD_STATUS = Gauge('model_loaded', 'Model load status (1=loaded, 0=not loaded)', ['model'])
ERROR_COUNT = Counter('api_errors_total', 'Total API errors', ['endpoint', 'error_type'])

# Pydantic models for API
class TicketInput(BaseModel):
    text: str = Field(..., description="Ticket text to classify", min_length=1, max_length=5000)
    
class BatchTicketInput(BaseModel):
    texts: List[str] = Field(..., description="List of ticket texts to classify", min_items=1, max_items=100)

class PredictionResult(BaseModel):
    text: str
    prediction: str
    confidence: float
    model: str
    timestamp: str

class BatchPredictionResult(BaseModel):
    results: List[PredictionResult]
    total_processed: int
    processing_time_ms: float

class HealthCheck(BaseModel):
    status: str
    model_loaded: bool
    timestamp: str
    version: str

# Initialize FastAPI app
app = FastAPI(
    title="CallCenterAI Classification API",
    description="AI-powered ticket classification for call center automation",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ModelService:
    """Service class to handle model loading and predictions"""
    
    def __init__(self):
        self.config = None
        self.tfidf_model = None
        self.label_mapping = None
        self.model_loaded = False
        self.load_time = None
        self._initialize()
    
    def _initialize(self):
        """Initialize the service"""
        try:
            self.config = load_config()
            self._load_label_mapping()
            self._load_tfidf_model()
            self.load_time = datetime.now()
            print("✅ ModelService initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing ModelService: {e}")
    
    def _load_label_mapping(self):
        """Load label mapping for predictions"""
        try:
            with open('data/processed/label_mapping.json', 'r') as f:
                label_data = json.load(f)
                # Extract the id_to_label mapping
                if isinstance(label_data, dict) and 'id_to_label' in label_data:
                    self.label_mapping = label_data['id_to_label']
                elif isinstance(label_data, dict):
                    self.label_mapping = label_data
                else:
                    raise ValueError(f"Unexpected label_data format: {type(label_data)}")
            print("✅ Label mapping loaded")
        except Exception as e:
            print(f"⚠️  Could not load label mapping: {e}")
            # Fallback mapping
            self.label_mapping = {
                '0': 'Access', '1': 'Administrative rights', '2': 'HR Support',
                '3': 'Hardware', '4': 'Internal Project', '5': 'Miscellaneous',
                '6': 'Purchase', '7': 'Storage'
            }
    
    def _load_tfidf_model(self):
        """Load the TF-IDF + SVM model"""
        try:
            model_path = 'artifacts/models/tfidf_svm/model.pkl'
            if os.path.exists(model_path):
                self.tfidf_model = joblib.load(model_path)
                self.model_loaded = True
                print("✅ TF-IDF + SVM model loaded successfully")
                return True
            else:
                print("❌ TF-IDF model not found. Run training first.")
                return False
        except Exception as e:
            print(f"❌ Error loading TF-IDF model: {e}")
            return False
    
    def predict_single(self, text: str) -> Dict[str, Any]:
        """Make prediction for a single text"""
        if not self.model_loaded or not self.tfidf_model:
            raise HTTPException(status_code=503, detail="Model not loaded")
        
        try:
            start_time = datetime.now()
            
            # Make prediction
            text_series = pd.Series([text])
            prediction = self.tfidf_model.predict(text_series)[0]
            probability = self.tfidf_model.predict_proba(text_series)[0]
            confidence = max(probability)
            
            end_time = datetime.now()
            
            return {
                'text': text,
                'prediction': prediction,
                'confidence': float(confidence),
                'model': 'TF-IDF + SVM',
                'timestamp': end_time.isoformat(),
                'processing_time_ms': (end_time - start_time).total_seconds() * 1000
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")
    
    def predict_batch(self, texts: List[str]) -> Dict[str, Any]:
        """Make predictions for multiple texts"""
        if not self.model_loaded or not self.tfidf_model:
            raise HTTPException(status_code=503, detail="Model not loaded")
        
        try:
            start_time = datetime.now()
            
            # Make predictions
            text_series = pd.Series(texts)
            predictions = self.tfidf_model.predict(text_series)
            probabilities = self.tfidf_model.predict_proba(text_series)
            
            results = []
            for i, (text, pred, proba) in enumerate(zip(texts, predictions, probabilities)):
                confidence = max(proba)
                results.append({
                    'text': text,
                    'prediction': pred,
                    'confidence': float(confidence),
                    'model': 'TF-IDF + SVM',
                    'timestamp': datetime.now().isoformat()
                })
            
            end_time = datetime.now()
            processing_time = (end_time - start_time).total_seconds() * 1000
            
            return {
                'results': results,
                'total_processed': len(texts),
                'processing_time_ms': processing_time
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")

# Initialize model service
model_service = ModelService()

# API Endpoints
@app.get("/", response_class=HTMLResponse)
async def serve_homepage():
    """Serve the web interface"""
    try:
        with open("index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Web interface not found. Please ensure index.html exists.</h1>", status_code=404)

@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint"""
    return HealthCheck(
        status="healthy" if model_service.model_loaded else "unhealthy",
        model_loaded=model_service.model_loaded,
        timestamp=datetime.now().isoformat(),
        version="2.0.0"
    )

@app.post("/predict", response_model=PredictionResult)
async def predict_single(ticket: TicketInput):
    """
    Classify a single ticket text
    
    - **text**: The ticket text to classify (1-5000 characters)
    
    Returns prediction with confidence score
    """
    start_time = time.time()
    try:
        result = model_service.predict_single(ticket.text)
        
        # Update Prometheus metrics
        REQUEST_COUNT.labels(method='POST', endpoint='/predict', status='success').inc()
        REQUEST_LATENCY.labels(endpoint='/predict').observe(time.time() - start_time)
        PREDICTION_COUNT.labels(model='tfidf_svm', predicted_class=result['prediction']).inc()
        PREDICTION_CONFIDENCE.labels(model='tfidf_svm').observe(result['confidence'])
        
        return PredictionResult(**result)
    except Exception as e:
        REQUEST_COUNT.labels(method='POST', endpoint='/predict', status='error').inc()
        ERROR_COUNT.labels(endpoint='/predict', error_type=type(e).__name__).inc()
        raise

@app.post("/predict/batch", response_model=BatchPredictionResult)
async def predict_batch(tickets: BatchTicketInput):
    """
    Classify multiple ticket texts in a single request
    
    - **texts**: List of ticket texts (1-100 items, each 1-5000 characters)
    
    Returns predictions for all texts with processing statistics
    """
    start_time = time.time()
    try:
        result = model_service.predict_batch(tickets.texts)
        
        # Update Prometheus metrics
        REQUEST_COUNT.labels(method='POST', endpoint='/predict/batch', status='success').inc()
        REQUEST_LATENCY.labels(endpoint='/predict/batch').observe(time.time() - start_time)
        
        # Track each prediction
        for pred_result in result['results']:
            PREDICTION_COUNT.labels(model='tfidf_svm', predicted_class=pred_result['prediction']).inc()
            PREDICTION_CONFIDENCE.labels(model='tfidf_svm').observe(pred_result['confidence'])
        
        return BatchPredictionResult(**result)
    except Exception as e:
        REQUEST_COUNT.labels(method='POST', endpoint='/predict/batch', status='error').inc()
        ERROR_COUNT.labels(endpoint='/predict/batch', error_type=type(e).__name__).inc()
        raise

@app.get("/classes")
async def get_classes():
    """Get available classification categories"""
    if model_service.label_mapping:
        # Get unique class names from the mapping values
        classes = sorted(set(str(v) for v in model_service.label_mapping.values()))
        return {
            "classes": classes,
            "total_classes": len(classes),
            "mapping": model_service.label_mapping
        }
    return {"error": "Label mapping not available"}

@app.get("/model/info")
async def get_model_info():
    """Get model information and statistics"""
    return {
        "model_type": "TF-IDF + LinearSVM",
        "model_loaded": model_service.model_loaded,
        "load_time": model_service.load_time.isoformat() if model_service.load_time else None,
        "config_available": model_service.config is not None,
        "classes_count": len(model_service.label_mapping) if model_service.label_mapping else 0
    }

# Mount Prometheus metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Update model load status gauge
if model_service.model_loaded:
    MODEL_LOAD_STATUS.labels(model='tfidf_svm').set(1)
else:
    MODEL_LOAD_STATUS.labels(model='tfidf_svm').set(0)

# Custom exception handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    REQUEST_COUNT.labels(method=request.method, endpoint=request.url.path, status='not_found').inc()
    return {"error": "Endpoint not found", "message": "Check /docs for available endpoints"}

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    ERROR_COUNT.labels(endpoint='internal', error_type='InternalServerError').inc()
    return {"error": "Internal server error", "message": "Please try again later"}

if __name__ == "__main__":
    print("🚀 Starting CallCenterAI API Server...")
    print("📊 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("💡 Single Prediction: POST http://localhost:8000/predict")
    print("📋 Batch Prediction: POST http://localhost:8000/predict/batch")
    
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )