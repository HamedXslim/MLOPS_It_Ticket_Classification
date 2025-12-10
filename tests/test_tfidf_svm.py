"""
Tests for TF-IDF + SVM model
"""

import pytest
import pandas as pd
import numpy as np
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.models.tfidf_svm import TfidfSVMModel


class TestTfidfSVMModel:
    """Test TF-IDF + SVM model"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.config = {
            'tfidf_svm': {
                'tfidf_params': {
                    'max_features': 1000,
                    'ngram_range': [1, 2],
                    'min_df': 1,
                    'max_df': 0.9
                },
                'svm_params': {
                    'C': 1.0,
                    'kernel': 'linear',
                    'random_state': 42
                },
                'calibration': {
                    'method': 'sigmoid',
                    'cv': 2  # Use 2-fold for small test datasets
                }
            }
        }
        
        # Create sample data with more examples per class for CV
        self.X_train = pd.Series([
            "This is a hardware issue with computer",
            "Need help with password reset access",
            "Storage problem with hard drive",
            "Hardware failure in server room",
            "Access denied login problem",
            "Storage quota exceeded error",
            "Computer screen not working hardware",
            "Cannot access shared folder",
            "Disk space running out storage",
            "Laptop keyboard broken hardware issue"
        ])
        
        self.y_train = pd.Series([
            "Hardware", "Access", "Storage", 
            "Hardware", "Access", "Storage",
            "Hardware", "Access", "Storage",
            "Hardware"
        ])
        
        self.X_test = pd.Series([
            "Computer not working hardware",
            "Cannot login access issue"
        ])
        
        self.y_test = pd.Series(["Hardware", "Access"])
    
    def test_model_initialization(self):
        """Test model initialization"""
        model = TfidfSVMModel(self.config)
        assert model.config == self.config['tfidf_svm']
        assert model.vectorizer is None
        assert model.pipeline is None
        assert not model.is_fitted
    
    def test_build_model(self):
        """Test model building"""
        model = TfidfSVMModel(self.config)
        pipeline = model.build_model()
        
        assert pipeline is not None
        assert model.pipeline is not None
        assert len(model.pipeline.steps) == 2
        assert model.pipeline.steps[0][0] == 'tfidf'
        assert model.pipeline.steps[1][0] == 'classifier'
    
    def test_train_model(self):
        """Test model training"""
        model = TfidfSVMModel(self.config)
        
        # Train model
        results = model.train(self.X_train, self.y_train)
        
        assert model.is_fitted
        assert 'train_metrics' in results
        assert 'model_params' in results
        
        # Check if metrics are reasonable
        train_metrics = results['train_metrics']
        assert 0 <= train_metrics['train_accuracy'] <= 1
        assert 0 <= train_metrics['train_f1_weighted'] <= 1
    
    def test_predict(self):
        """Test model prediction"""
        model = TfidfSVMModel(self.config)
        model.train(self.X_train, self.y_train)
        
        # Make predictions
        predictions = model.predict(self.X_test)
        
        assert len(predictions) == len(self.X_test)
        assert all(pred in self.y_train.unique() for pred in predictions)
    
    def test_predict_proba(self):
        """Test probability prediction"""
        model = TfidfSVMModel(self.config)
        model.train(self.X_train, self.y_train)
        
        # Make probability predictions
        probabilities = model.predict_proba(self.X_test)
        
        assert probabilities.shape[0] == len(self.X_test)
        assert probabilities.shape[1] == len(self.y_train.unique())
        
        # Check if probabilities sum to 1
        prob_sums = np.sum(probabilities, axis=1)
        np.testing.assert_array_almost_equal(prob_sums, np.ones(len(self.X_test)))
    
    def test_cross_validate(self):
        """Test cross-validation"""
        model = TfidfSVMModel(self.config)
        
        cv_results = model.cross_validate(self.X_train, self.y_train, cv=2)
        
        assert 'cv_f1_weighted_mean' in cv_results
        assert 'cv_f1_weighted_std' in cv_results
        
        # Check if CV scores are reasonable
        assert 0 <= cv_results['cv_f1_weighted_mean'] <= 1
        assert cv_results['cv_f1_weighted_std'] >= 0
    
    def test_get_model_params(self):
        """Test getting model parameters"""
        model = TfidfSVMModel(self.config)
        model.build_model()
        
        params = model.get_model_params()
        
        assert isinstance(params, dict)
        assert len(params) > 0
        
        # Check if key parameters are present
        tfidf_params = [key for key in params.keys() if key.startswith('tfidf__')]
        classifier_params = [key for key in params.keys() if key.startswith('classifier__')]
        
        assert len(tfidf_params) > 0
        assert len(classifier_params) > 0


if __name__ == "__main__":
    pytest.main([__file__])