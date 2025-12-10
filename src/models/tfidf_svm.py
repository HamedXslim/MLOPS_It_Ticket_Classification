"""
TF-IDF + SVM Model for ticket classification
"""

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import cross_val_score, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import joblib
import logging
import os
from typing import Dict, Any, Tuple, Optional

logger = logging.getLogger(__name__)


class TfidfSVMModel:
    """TF-IDF + SVM Model with probability calibration"""
    
    def __init__(self, config: dict):
        self.config = config.get('tfidf_svm', {})
        self.tfidf_params = self.config.get('tfidf_params', {})
        self.svm_params = self.config.get('svm_params', {})
        self.calibration_params = self.config.get('calibration', {})
        
        # Initialize components
        self.vectorizer = None
        self.model = None
        self.pipeline = None
        self.is_fitted = False
        
        logger.info("Initialized TF-IDF + SVM model")
    
    def _create_vectorizer(self) -> TfidfVectorizer:
        """Create TF-IDF vectorizer with configured parameters"""
        default_params = {
            'max_features': 10000,
            'ngram_range': (1, 3),
            'min_df': 2,
            'max_df': 0.95,
            'stop_words': 'english',
            'sublinear_tf': True
        }
        
        # Update with config parameters
        params = {**default_params, **self.tfidf_params}
        
        # Ensure ngram_range is a tuple
        if 'ngram_range' in params and isinstance(params['ngram_range'], list):
            params['ngram_range'] = tuple(params['ngram_range'])
        
        logger.info(f"Creating TF-IDF vectorizer with params: {params}")
        return TfidfVectorizer(**params)
    
    def _create_svm_model(self) -> LinearSVC:
        """Create Linear SVM model with configured parameters"""
        default_params = {
            'C': 1.0,
            'random_state': 42,
            'class_weight': 'balanced',
            'dual': False,  # Set to False for better performance with large datasets
            'max_iter': 10000
        }
        
        # Update with config parameters
        params = {**default_params, **self.svm_params}
        
        # Remove invalid parameters for LinearSVC
        params.pop('kernel', None)  # LinearSVC doesn't have kernel parameter
        params.pop('probability', None)  # LinearSVC doesn't have probability parameter
        
        logger.info(f"Creating Linear SVM with params: {params}")
        return LinearSVC(**params)
    
    def _create_calibrated_model(self, base_model: LinearSVC) -> CalibratedClassifierCV:
        """Create calibrated classifier for probability estimates"""
        calibration_params = {
            'method': 'sigmoid',
            'cv': 3
        }
        calibration_params.update(self.calibration_params)
        
        logger.info(f"Creating calibrated classifier with params: {calibration_params}")
        return CalibratedClassifierCV(base_model, **calibration_params)
    
    def build_model(self) -> Pipeline:
        """Build the complete TF-IDF + SVM pipeline"""
        
        # Create components
        self.vectorizer = self._create_vectorizer()
        base_svm = self._create_svm_model()
        calibrated_svm = self._create_calibrated_model(base_svm)
        
        # Create pipeline
        self.pipeline = Pipeline([
            ('tfidf', self.vectorizer),
            ('classifier', calibrated_svm)
        ])
        
        logger.info("Built TF-IDF + SVM pipeline")
        return self.pipeline
    
    def train(
        self, 
        X_train: pd.Series, 
        y_train: pd.Series,
        X_val: Optional[pd.Series] = None,
        y_val: Optional[pd.Series] = None
    ) -> Dict[str, Any]:
        """Train the model"""
        
        logger.info("Starting TF-IDF + SVM training...")
        
        if self.pipeline is None:
            self.build_model()
        
        # Convert to numpy arrays
        X_train_array = X_train.values if isinstance(X_train, pd.Series) else X_train
        y_train_array = y_train.values if isinstance(y_train, pd.Series) else y_train
        
        logger.info(f"[TRAINING] Training TF-IDF vectorizer on {len(X_train_array)} samples...")
        
        # Train the model
        self.pipeline.fit(X_train_array, y_train_array)
        self.is_fitted = True
        
        logger.info("[SUCCESS] Model training completed")
        
        # Calculate training metrics
        logger.info("[METRICS] Calculating training metrics...")
        train_pred = self.pipeline.predict(X_train_array)
        train_metrics = self._calculate_metrics(y_train_array, train_pred, prefix="train_")
        
        results = {
            'train_metrics': train_metrics,
            'model_params': self.get_model_params()
        }
        
        # Calculate validation metrics if validation data provided
        if X_val is not None and y_val is not None:
            logger.info("[METRICS] Calculating validation metrics...")
            X_val_array = X_val.values if isinstance(X_val, pd.Series) else X_val
            y_val_array = y_val.values if isinstance(y_val, pd.Series) else y_val
            
            val_pred = self.pipeline.predict(X_val_array)
            val_metrics = self._calculate_metrics(y_val_array, val_pred, prefix="val_")
            results['val_metrics'] = val_metrics
        
        # Perform cross-validation
        logger.info("[CV] Performing cross-validation...")
        cv_results = self.cross_validate(X_train, y_train)
        results['cv_metrics'] = cv_results
        
        return results
    
    def predict(self, X: pd.Series) -> np.ndarray:
        """Make predictions"""
        if not self.is_fitted:
            raise ValueError("Model must be trained before making predictions")
        
        X_array = X.values if isinstance(X, pd.Series) else X
        return self.pipeline.predict(X_array)
    
    def predict_proba(self, X: pd.Series) -> np.ndarray:
        """Make probability predictions"""
        if not self.is_fitted:
            raise ValueError("Model must be trained before making predictions")
        
        X_array = X.values if isinstance(X, pd.Series) else X
        return self.pipeline.predict_proba(X_array)
    
    def cross_validate(
        self, 
        X: pd.Series, 
        y: pd.Series, 
        cv: int = 2,
        scoring: str = 'f1_weighted'
    ) -> Dict[str, float]:
        """Perform cross-validation"""
        
        logger.info(f"Performing {cv}-fold cross-validation...")
        
        if self.pipeline is None:
            self.build_model()
        
        X_array = X.values if isinstance(X, pd.Series) else X
        y_array = y.values if isinstance(y, pd.Series) else y
        
        cv_scores = cross_val_score(
            self.pipeline, X_array, y_array, 
            cv=cv, scoring=scoring, n_jobs=-1
        )
        
        cv_results = {
            f'cv_{scoring}_mean': cv_scores.mean(),
            f'cv_{scoring}_std': cv_scores.std()
        }
        
        logger.info(f"Cross-validation {scoring}: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        return cv_results
    
    def hyperparameter_tuning(
        self, 
        X_train: pd.Series, 
        y_train: pd.Series,
        param_grid: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Perform hyperparameter tuning using GridSearchCV"""
        
        logger.info("Starting hyperparameter tuning...")
        
        if self.pipeline is None:
            self.build_model()
        
        # Default parameter grid if none provided
        if param_grid is None:
            param_grid = {
                'tfidf__max_features': [5000, 10000, 15000],
                'tfidf__ngram_range': [(1, 1), (1, 2), (1, 3)],
                'classifier__base_estimator__C': [0.1, 1.0, 10.0],
            }
        
        X_array = X_train.values if isinstance(X_train, pd.Series) else X_train
        y_array = y_train.values if isinstance(y_train, pd.Series) else y_train
        
        # Perform grid search
        grid_search = GridSearchCV(
            self.pipeline,
            param_grid,
            cv=3,
            scoring='f1_weighted',
            n_jobs=-1,
            verbose=1
        )
        
        grid_search.fit(X_array, y_array)
        
        # Update pipeline with best parameters
        self.pipeline = grid_search.best_estimator_
        self.is_fitted = True
        
        results = {
            'best_params': grid_search.best_params_,
            'best_score': grid_search.best_score_,
            'cv_results': grid_search.cv_results_
        }
        
        logger.info(f"Best parameters: {grid_search.best_params_}")
        logger.info(f"Best CV score: {grid_search.best_score_:.4f}")
        
        return results
    
    def get_model_params(self) -> Dict[str, Any]:
        """Get model parameters"""
        if self.pipeline is None:
            return {}
        
        params = {}
        for step_name, step in self.pipeline.steps:
            step_params = step.get_params()
            for param_name, param_value in step_params.items():
                params[f"{step_name}__{param_name}"] = param_value
        
        return params
    
    def _calculate_metrics(
        self, 
        y_true: np.ndarray, 
        y_pred: np.ndarray, 
        prefix: str = ""
    ) -> Dict[str, float]:
        """Calculate classification metrics"""
        
        accuracy = accuracy_score(y_true, y_pred)
        precision_macro, recall_macro, f1_macro, _ = precision_recall_fscore_support(
            y_true, y_pred, average='macro'
        )
        precision_weighted, recall_weighted, f1_weighted, _ = precision_recall_fscore_support(
            y_true, y_pred, average='weighted'
        )
        
        metrics = {
            f"{prefix}accuracy": accuracy,
            f"{prefix}precision_macro": precision_macro,
            f"{prefix}recall_macro": recall_macro,
            f"{prefix}f1_macro": f1_macro,
            f"{prefix}precision_weighted": precision_weighted,
            f"{prefix}recall_weighted": recall_weighted,
            f"{prefix}f1_weighted": f1_weighted,
        }
        
        return metrics
    
    def save_model(self, model_path: str) -> None:
        """Save the trained model"""
        if not self.is_fitted:
            raise ValueError("Model must be trained before saving")
        
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        joblib.dump(self.pipeline, model_path)
        logger.info(f"Model saved to: {model_path}")
    
    def load_model(self, model_path: str) -> None:
        """Load a trained model"""
        self.pipeline = joblib.load(model_path)
        self.is_fitted = True
        logger.info(f"Model loaded from: {model_path}")
    
    def get_feature_importance(self, feature_names: Optional[list] = None) -> pd.DataFrame:
        """Get feature importance from the SVM model"""
        if not self.is_fitted:
            raise ValueError("Model must be trained before getting feature importance")
        
        # Get the calibrated classifier
        calibrated_clf = self.pipeline.named_steps['classifier']
        # Get the base SVM classifier
        svm_clf = calibrated_clf.calibrated_classifiers_[0].base_estimator
        
        # Get feature names from vectorizer if not provided
        if feature_names is None:
            feature_names = self.pipeline.named_steps['tfidf'].get_feature_names_out()
        
        # Get coefficients (feature importance for linear models)
        if hasattr(svm_clf, 'coef_'):
            # For multiclass, take mean of absolute coefficients across classes
            coef = np.abs(svm_clf.coef_).mean(axis=0)
            
            feature_importance = pd.DataFrame({
                'feature': feature_names,
                'importance': coef
            }).sort_values('importance', ascending=False)
            
            return feature_importance
        else:
            logger.warning("Model does not have feature importance (coef_) attribute")
            return pd.DataFrame()