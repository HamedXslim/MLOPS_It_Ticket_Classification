"""
MLflow utilities for experiment tracking and model registry
"""

import mlflow
import mlflow.sklearn
import mlflow.transformers
from mlflow.tracking import MlflowClient
import logging
import os
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

logger = logging.getLogger(__name__)


class MLflowTracker:
    """MLflow experiment tracking utilities"""
    
    def __init__(self, config: dict):
        self.config = config.get('mlflow', {})
        self.experiment_name = self.config.get('experiment_name', 'CallCenterAI_Classification')
        self.tracking_uri = self.config.get('tracking_uri', 'file:./mlruns')
        
        # Set up MLflow
        mlflow.set_tracking_uri(self.tracking_uri)
        
        # Create or get experiment
        try:
            experiment = mlflow.get_experiment_by_name(self.experiment_name)
            if experiment is None:
                experiment_id = mlflow.create_experiment(
                    name=self.experiment_name,
                    artifact_location=self.config.get('artifact_location', './artifacts')
                )
                logger.info(f"Created new experiment: {self.experiment_name}")
            else:
                experiment_id = experiment.experiment_id
                logger.info(f"Using existing experiment: {self.experiment_name}")
                
            mlflow.set_experiment(self.experiment_name)
            
        except Exception as e:
            logger.error(f"Error setting up MLflow experiment: {str(e)}")
            raise
    
    def start_run(self, run_name: str, tags: Optional[Dict[str, str]] = None) -> None:
        """Start a new MLflow run"""
        all_tags = self.config.get('tags', {}).copy()
        if tags:
            all_tags.update(tags)
        
        mlflow.start_run(run_name=run_name, tags=all_tags)
        logger.info(f"Started MLflow run: {run_name}")
    
    def end_run(self) -> None:
        """End current MLflow run"""
        mlflow.end_run()
        logger.info("Ended MLflow run")
    
    def log_params(self, params: Dict[str, Any]) -> None:
        """Log parameters to MLflow"""
        for key, value in params.items():
            mlflow.log_param(key, value)
    
    def log_metrics(self, metrics: Dict[str, float], step: Optional[int] = None) -> None:
        """Log metrics to MLflow"""
        for key, value in metrics.items():
            mlflow.log_metric(key, value, step=step)
    
    def log_model(self, model, model_name: str, **kwargs) -> None:
        """Log model to MLflow"""
        if hasattr(model, 'fit'):  # Sklearn-like model
            mlflow.sklearn.log_model(model, model_name, **kwargs)
        else:  # Transformer model
            mlflow.transformers.log_model(model, model_name, **kwargs)
    
    def log_artifact(self, local_path: str, artifact_path: Optional[str] = None) -> None:
        """Log artifact to MLflow"""
        mlflow.log_artifact(local_path, artifact_path)
    
    def calculate_and_log_metrics(
        self, 
        y_true: np.ndarray, 
        y_pred: np.ndarray, 
        y_pred_proba: Optional[np.ndarray] = None,
        prefix: str = ""
    ) -> Dict[str, float]:
        """Calculate and log classification metrics"""
        
        # Basic metrics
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
        
        # Log metrics
        self.log_metrics(metrics)
        
        return metrics
    
    def create_and_log_confusion_matrix(
        self, 
        y_true: np.ndarray, 
        y_pred: np.ndarray, 
        labels: list,
        title: str = "Confusion Matrix"
    ) -> str:
        """Create and log confusion matrix plot"""
        
        # Create confusion matrix
        cm = confusion_matrix(y_true, y_pred, labels=labels)
        
        # Create plot
        plt.figure(figsize=(12, 10))
        sns.heatmap(
            cm, 
            annot=True, 
            fmt='d', 
            cmap='Blues',
            xticklabels=labels,
            yticklabels=labels
        )
        plt.title(title)
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
        plt.xticks(rotation=45)
        plt.yticks(rotation=0)
        plt.tight_layout()
        
        # Save and log
        plot_path = f"artifacts/plots/confusion_matrix_{title.lower().replace(' ', '_')}.png"
        os.makedirs(os.path.dirname(plot_path), exist_ok=True)
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.log_artifact(plot_path)
        
        return plot_path
    
    def log_classification_report(
        self, 
        y_true: np.ndarray, 
        y_pred: np.ndarray, 
        labels: list,
        filename: str = "classification_report.txt"
    ) -> str:
        """Create and log detailed classification report"""
        from sklearn.metrics import classification_report
        
        # Generate report
        report = classification_report(
            y_true, y_pred, target_names=labels, digits=4
        )
        
        # Save report
        report_path = f"artifacts/reports/{filename}"
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        
        with open(report_path, 'w') as f:
            f.write("Classification Report\n")
            f.write("=" * 50 + "\n\n")
            f.write(report)
        
        # Log as artifact
        self.log_artifact(report_path)
        
        return report_path


def setup_mlflow_tracking(config: dict) -> MLflowTracker:
    """Set up MLflow tracking"""
    return MLflowTracker(config)