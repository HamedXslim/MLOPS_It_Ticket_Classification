# 🚀 CallCenterAI FastAPI Usage Guide

## 📋 Overview

Your CallCenterAI model is now available as a REST API! You can use it to classify support tickets in real-time through HTTP requests or the web interface.

---

## 🏃 Quick Start

### 1️⃣ Start the API Server

```bash
cd "c:\Users\wsi\Desktop\Mlops"
python api.py
```

The server will start on: **http://localhost:8000**

### 2️⃣ Access the Web Interface

Open in your browser: **http://localhost:8000/docs**

Or use the custom web interface: Open `web_interface.html` in your browser

---

## 📡 API Endpoints

### 🏠 Root Endpoint
```
GET /
```
Returns basic API information.

### 🩺 Health Check
```
GET /health
```
Check if the API and model are ready.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2025-10-23T02:30:00",
  "version": "2.0.0"
}
```

### 🔍 Single Prediction
```
POST /predict
```
Classify a single ticket.

**Request:**
```json
{
  "text": "My computer won't start and the screen is black"
}
```

**Response:**
```json
{
  "text": "My computer won't start and the screen is black",
  "prediction": "Hardware",
  "confidence": 0.860,
  "model": "TF-IDF + SVM",
  "timestamp": "2025-10-23T02:30:00"
}
```

### 📋 Batch Prediction
```
POST /predict/batch
```
Classify multiple tickets at once.

**Request:**
```json
{
  "texts": [
    "My computer won't start",
    "I need access to shared folder",
    "Payroll questions"
  ]
}
```

**Response:**
```json
{
  "results": [
    {
      "text": "My computer won't start",
      "prediction": "Hardware",
      "confidence": 0.860,
      "model": "TF-IDF + SVM",
      "timestamp": "2025-10-23T02:30:00"
    }
  ],
  "total_processed": 3,
  "processing_time_ms": 45.2
}
```

### 🏷️ Available Classes
```
GET /classes
```
Get all available classification categories.

**Response:**
```json
{
  "classes": [
    "Hardware",
    "HR Support", 
    "Access",
    "Storage",
    "Purchase",
    "Administrative rights",
    "Internal Project",
    "Miscellaneous"
  ],
  "total_classes": 8
}
```

### ℹ️ Model Information
```
GET /model/info
```
Get detailed model information.

---

## 💻 Usage Examples

### Python Client Example
```python
import requests
import json

API_URL = "http://localhost:8000"

# Single prediction
def classify_ticket(text):
    response = requests.post(
        f"{API_URL}/predict",
        json={"text": text}
    )
    return response.json()

# Example usage
result = classify_ticket("My printer is not working")
print(f"Category: {result['prediction']}")
print(f"Confidence: {result['confidence']:.1%}")
```

### JavaScript/Web Example
```javascript
async function classifyTicket(text) {
    const response = await fetch('http://localhost:8000/predict', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ text: text })
    });
    
    const result = await response.json();
    return result;
}

// Usage
classifyTicket("I can't log into my account")
    .then(result => {
        console.log(`Prediction: ${result.prediction}`);
        console.log(`Confidence: ${(result.confidence * 100).toFixed(1)}%`);
    });
```

### cURL Example
```bash
# Single prediction
curl -X POST "http://localhost:8000/predict" \
     -H "Content-Type: application/json" \
     -d '{"text": "My computer screen is flickering"}'

# Health check
curl -X GET "http://localhost:8000/health"

# Get available classes
curl -X GET "http://localhost:8000/classes"
```

### PowerShell Example
```powershell
# Single prediction
$body = @{
    text = "I need help with my payroll"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/predict" `
                  -Method Post `
                  -ContentType "application/json" `
                  -Body $body
```

---

## 🌐 Web Interface Features

The included web interface (`web_interface.html`) provides:

- ✅ **Easy ticket classification** - Just type and click
- 📊 **Visual confidence display** - See prediction confidence bars
- 🎯 **Example buttons** - Try pre-made examples
- 🎨 **Modern UI** - Clean and responsive design
- ⚡ **Real-time predictions** - Instant results

**To use:**
1. Start the API server: `python api.py`
2. Open `web_interface.html` in your browser
3. Enter ticket text and get instant classifications!

---

## 🔧 Configuration Options

### Server Configuration
```python
# In api.py, modify these settings:
uvicorn.run(
    "api:app",
    host="0.0.0.0",      # Change to "127.0.0.1" for local only
    port=8000,           # Change port if needed
    reload=True,         # Set to False in production
    log_level="info"     # Options: "debug", "info", "warning", "error"
)
```

### CORS Settings
```python
# Modify allowed origins in api.py:
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Specific origins
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

---

## 🚨 Troubleshooting

### Common Issues:

**1. "Model not loaded" error**
- Ensure the TF-IDF model exists at `artifacts/models/tfidf_svm/model.pkl`
- Run training first: `python src/training/train_tfidf_svm.py`

**2. "Port already in use"**
- Change the port in `api.py`: `port=8001`
- Or kill existing process: `netstat -ano | findstr :8000`

**3. CORS errors in browser**
- The API includes CORS headers for development
- For production, specify exact origins

**4. Slow predictions**
- Normal for first prediction (model loading)
- Subsequent predictions are fast (~50ms)

---

## 📈 Performance Metrics

- **Single prediction**: ~50ms average
- **Batch predictions**: ~10ms per item
- **Model accuracy**: 84.3%
- **Memory usage**: ~100MB
- **Startup time**: ~3-5 seconds

---

## 🚀 Deployment Options

### Local Development
```bash
python api.py
```

### Production with Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker api:app
```

### Docker Deployment
```dockerfile
# Add to Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 🎯 Integration Examples

### Help Desk Integration
```python
# Example: Auto-route tickets
def route_ticket(ticket_text):
    result = classify_ticket(ticket_text)
    
    routing_map = {
        'Hardware': 'IT Support Team',
        'HR Support': 'Human Resources',
        'Access': 'Security Team',
        'Storage': 'IT Infrastructure'
    }
    
    return routing_map.get(result['prediction'], 'General Support')
```

### Chatbot Integration
```python
# Example: Suggest solutions based on category
def suggest_solution(ticket_text):
    result = classify_ticket(ticket_text)
    category = result['prediction']
    confidence = result['confidence']
    
    if confidence > 0.8:
        solutions = {
            'Hardware': 'Try restarting your device...',
            'Access': 'Please contact your manager...',
            'HR Support': 'Check the employee portal...'
        }
        return solutions.get(category, 'Please contact support')
    else:
        return 'Let me connect you with a human agent'
```

---

## ✅ Next Steps

1. **Start the API**: `python api.py`
2. **Test the web interface**: Open `web_interface.html`
3. **Try the examples**: Use the provided code snippets
4. **Integrate with your system**: Use the API endpoints
5. **Monitor performance**: Check `/health` endpoint regularly

---

*Your CallCenterAI model is now ready for production use! 🎉*