"""
Integration tests for main API
Tests end-to-end functionality with real API endpoints
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from api import app


class TestAPIIntegration:
    """Integration tests for main API"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    def test_root_endpoint(self, client):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
    
    def test_health_endpoint(self, client):
        """Test health check"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ["healthy", "degraded"]
        assert "model_loaded" in data
        assert "timestamp" in data
    
    def test_classes_endpoint(self, client):
        """Test classes endpoint"""
        response = client.get("/classes")
        assert response.status_code == 200
        data = response.json()
        assert "classes" in data
        assert "total_classes" in data
        assert len(data["classes"]) == data["total_classes"]
        
        # Verify expected classes
        expected_classes = [
            "Hardware", "Software", "Network", "Storage/Access",
            "Email/Communication", "Security/Access", "HR Support", "Others"
        ]
        for cls in expected_classes:
            assert cls in data["classes"]
    
    def test_single_prediction(self, client):
        """Test single ticket prediction"""
        test_cases = [
            {
                "text": "My computer won't start",
                "expected_category": "Hardware"
            },
            {
                "text": "I need access to the shared folder",
                "expected_category": "Storage/Access"
            },
            {
                "text": "Password reset required",
                "expected_category": "Security/Access"
            }
        ]
        
        for case in test_cases:
            response = client.post("/predict", json={"text": case["text"]})
            assert response.status_code == 200
            data = response.json()
            
            # Verify response structure
            assert "text" in data
            assert "prediction" in data
            assert "confidence" in data
            assert "model" in data
            assert "timestamp" in data
            
            # Verify confidence is reasonable
            assert 0 <= data["confidence"] <= 1
            
            # Verify prediction is valid class
            response_classes = client.get("/classes")
            valid_classes = response_classes.json()["classes"]
            assert data["prediction"] in valid_classes
    
    def test_batch_prediction(self, client):
        """Test batch prediction"""
        texts = [
            "Computer hardware failure",
            "Need help with email configuration",
            "Network connectivity issues"
        ]
        
        response = client.post("/predict/batch", json={"texts": texts})
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "results" in data
        assert "total_processed" in data
        assert "processing_time_ms" in data
        
        # Verify all texts processed
        assert data["total_processed"] == len(texts)
        assert len(data["results"]) == len(texts)
        
        # Verify each result
        for i, result in enumerate(data["results"]):
            assert "text" in result
            assert result["text"] == texts[i]
            assert "prediction" in result
            assert "confidence" in result
            assert 0 <= result["confidence"] <= 1
    
    def test_metrics_endpoint(self, client):
        """Test Prometheus metrics endpoint"""
        response = client.get("/metrics")
        assert response.status_code == 200
        
        # Check for expected metrics
        content = response.content.decode('utf-8')
        assert "api_requests_total" in content or "# HELP" in content
    
    def test_validation_errors(self, client):
        """Test input validation"""
        # Empty text
        response = client.post("/predict", json={"text": ""})
        assert response.status_code == 422
        
        # Missing text field
        response = client.post("/predict", json={})
        assert response.status_code == 422
        
        # Text too long (> 5000 chars)
        response = client.post("/predict", json={"text": "a" * 6000})
        assert response.status_code == 422
        
        # Empty batch
        response = client.post("/predict/batch", json={"texts": []})
        assert response.status_code == 422
        
        # Batch too large (> 100 items)
        response = client.post("/predict/batch", json={"texts": ["test"] * 101})
        assert response.status_code == 422
    
    def test_error_handling(self, client):
        """Test error handling"""
        # Invalid endpoint
        response = client.get("/invalid")
        assert response.status_code == 404
        
        # Invalid method
        response = client.get("/predict")
        assert response.status_code == 405


class TestAPIPerformance:
    """Performance tests for API"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    def test_prediction_latency(self, client):
        """Test prediction is fast enough"""
        import time
        
        start = time.time()
        response = client.post("/predict", json={
            "text": "Computer won't start"
        })
        latency = time.time() - start
        
        assert response.status_code == 200
        # Should be under 1 second for single prediction
        assert latency < 1.0
    
    def test_batch_efficiency(self, client):
        """Test batch prediction is efficient"""
        import time
        
        texts = ["Test ticket"] * 10
        
        start = time.time()
        response = client.post("/predict/batch", json={"texts": texts})
        latency = time.time() - start
        
        assert response.status_code == 200
        # Batch should be faster than individual predictions
        # 10 tickets should take less than 5 seconds
        assert latency < 5.0


class TestAPISecurity:
    """Security tests for API"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    def test_sql_injection_prevention(self, client):
        """Test SQL injection attempts are handled"""
        malicious_texts = [
            "'; DROP TABLE tickets; --",
            "1' OR '1'='1",
            "<script>alert('xss')</script>"
        ]
        
        for text in malicious_texts:
            response = client.post("/predict", json={"text": text})
            # Should either process or reject, but not crash
            assert response.status_code in [200, 400, 422]
    
    def test_large_payload_rejection(self, client):
        """Test large payloads are rejected"""
        # Very large text
        response = client.post("/predict", json={"text": "a" * 100000})
        assert response.status_code == 422
    
    def test_content_type_validation(self, client):
        """Test content type validation"""
        # Wrong content type
        response = client.post(
            "/predict",
            data="text=test",
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code in [415, 422]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
