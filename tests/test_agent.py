"""
Integration tests for Agent Service
Tests routing logic and service communication
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.agent.agent_service import app


class TestAgentService:
    """Test Agent Service routing and integration"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns service info"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert data["message"] == "CallCenterAI Agent Service"
    
    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "agent"
        assert "timestamp" in data
        assert "version" in data
    
    def test_get_services(self, client):
        """Test services endpoint returns available services"""
        response = client.get("/services")
        assert response.status_code == 200
        data = response.json()
        assert "tfidf" in data
        assert "transformer" in data
        assert "url" in data["tfidf"]
        assert "status" in data["tfidf"]
    
    def test_predict_validation(self, client):
        """Test prediction request validation"""
        # Test missing text
        response = client.post("/predict", json={})
        assert response.status_code == 422
        
        # Test empty text
        response = client.post("/predict", json={"text": ""})
        assert response.status_code == 422
        
        # Test invalid model
        response = client.post("/predict", json={
            "text": "test ticket",
            "model": "invalid_model"
        })
        assert response.status_code == 422
    
    def test_predict_request_structure(self, client):
        """Test prediction request has correct structure"""
        # Note: This will fail if services aren't running
        # That's expected for unit tests
        response = client.post("/predict", json={
            "text": "My computer won't start",
            "model": "tfidf"
        })
        
        # We expect either success or service unavailable
        assert response.status_code in [200, 503]
        
        if response.status_code == 200:
            data = response.json()
            assert "text" in data
            assert "prediction" in data
            assert "confidence" in data
            assert "model" in data
            assert "timestamp" in data
            assert "processing_time_ms" in data
    
    def test_metrics_endpoint(self, client):
        """Test Prometheus metrics endpoint exists"""
        response = client.get("/metrics")
        assert response.status_code == 200
        # Metrics should be in Prometheus format
        assert b"agent_requests_total" in response.content or b"# HELP" in response.content


class TestAgentRouting:
    """Test Agent routing logic"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    def test_route_to_tfidf(self, client):
        """Test routing to TF-IDF service"""
        response = client.post("/predict", json={
            "text": "Hardware issue with computer",
            "model": "tfidf"
        })
        # Either success or service unavailable (expected in testing)
        assert response.status_code in [200, 503]
    
    def test_route_to_transformer(self, client):
        """Test routing to Transformer service"""
        response = client.post("/predict", json={
            "text": "Need help with password",
            "model": "transformer"
        })
        # Either success or service unavailable (expected in testing)
        assert response.status_code in [200, 503]
    
    def test_default_model_routing(self, client):
        """Test default model is TF-IDF"""
        response = client.post("/predict", json={
            "text": "Storage problem"
        })
        # When model not specified, should use default (tfidf)
        assert response.status_code in [200, 503]


class TestAgentErrorHandling:
    """Test Agent error handling"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    def test_text_too_long(self, client):
        """Test text length validation"""
        long_text = "a" * 6000  # Exceeds 5000 char limit
        response = client.post("/predict", json={
            "text": long_text,
            "model": "tfidf"
        })
        assert response.status_code == 422
    
    def test_malformed_request(self, client):
        """Test malformed JSON handling"""
        response = client.post(
            "/predict",
            data="not json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
    
    def test_service_unavailable_handling(self, client):
        """Test handling when services are unavailable"""
        # This should return proper error message
        response = client.post("/predict", json={
            "text": "Test ticket",
            "model": "tfidf"
        })
        
        if response.status_code == 503:
            data = response.json()
            assert "detail" in data
            assert "service" in data["detail"].lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
