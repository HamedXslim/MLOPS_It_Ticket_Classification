"""
Training script for Transformer model (DistilBERT multilingual)
"""

import os
import sys
import pandas as pd
import json
import numpy as np
import warnings

# Suppress some warnings for cleaner output
warnings.filterwarnings("ignore", category=UserWarning)

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.utils.config_utils import load_config, validate_config, create_directories
from src.utils.logging_utils import setup_logging, log_experiment_info
from src.utils.mlflow_utils import setup_mlflow_tracking
from src.models.transformer import TransformerModel


def load_processed_data(config):
    """Load processed training and validation data"""
    
    dataset_config = config['dataset']
    
    # Load training data
    train_df = pd.read_csv('data/processed/train.csv')
    X_train = train_df[dataset_config['text_column']]
    y_train = train_df[dataset_config['target_column']]
    
    # Load validation data
    val_df = pd.read_csv('data/processed/val.csv')
    X_val = val_df[dataset_config['text_column']]
    y_val = val_df[dataset_config['target_column']]
    
    # Load label mapping
    with open('data/processed/label_mapping.json', 'r') as f:
        label_mapping = json.load(f)
    
    return X_train, y_train, X_val, y_val, label_mapping


def main():
    """Main function for Transformer training"""
    
    # Load configuration
    config = load_config()
    validate_config(config)
    create_directories(config)
    
    # Set up logging
    logger = setup_logging(config)
    log_experiment_info(logger, config)
    
    logger.info("Starting Transformer model training...")
    
    try:
        # Load processed data
        X_train, y_train, X_val, y_val, label_mapping = load_processed_data(config)
        
        logger.info(f"Training data: {len(X_train)} samples")
        logger.info(f"Validation data: {len(X_val)} samples")
        logger.info(f"Number of classes: {label_mapping['num_labels']}")
        
        # Update config with number of labels
        config['transformer']['num_labels'] = label_mapping['num_labels']
        
        # Set up MLflow tracking
        mlflow_tracker = setup_mlflow_tracking(config)
        
        # Start MLflow run
        run_name = f"transformer_{config['transformer']['name']}"
        mlflow_tracker.start_run(
            run_name=run_name,
            tags={
                "model_type": "transformer",
                "base_model": config['transformer']['model_name'],
                "framework": "huggingface_transformers"
            }
        )
        
        # Initialize model
        model = TransformerModel(config)
        
        # Log model parameters
        model_params = config['transformer'].copy()
        model_params.update({
            'num_classes': label_mapping['num_labels'],
            'train_samples': len(X_train),
            'val_samples': len(X_val)
        })
        mlflow_tracker.log_params(model_params)
        
        # Train model
        logger.info(f"Training Transformer model: {config['transformer']['model_name']}")
        logger.info("This may take a while depending on your hardware...")
        
        training_results = model.train(X_train, y_train, X_val, y_val)
        
        # Log training metrics
        if 'train_metrics' in training_results:
            mlflow_tracker.log_metrics(training_results['train_metrics'])
        
        if 'val_metrics' in training_results:
            mlflow_tracker.log_metrics(training_results['val_metrics'])
        
        # Make predictions for detailed evaluation
        logger.info("Making predictions for detailed evaluation...")
        
        y_train_pred = model.predict(X_train)
        y_train_proba = model.predict_proba(X_train)
        
        y_val_pred = model.predict(X_val)
        y_val_proba = model.predict_proba(X_val)
        
        # Calculate and log detailed metrics
        train_metrics = mlflow_tracker.calculate_and_log_metrics(
            y_train.values, y_train_pred, y_train_proba, prefix="detailed_train_"
        )
        
        val_metrics = mlflow_tracker.calculate_and_log_metrics(
            y_val.values, y_val_pred, y_val_proba, prefix="detailed_val_"
        )
        
        # Create and log confusion matrices
        train_cm_path = mlflow_tracker.create_and_log_confusion_matrix(
            y_train.values, y_train_pred, label_mapping['labels'],
            title="Transformer Training Confusion Matrix"
        )
        
        val_cm_path = mlflow_tracker.create_and_log_confusion_matrix(
            y_val.values, y_val_pred, label_mapping['labels'],
            title="Transformer Validation Confusion Matrix"
        )
        
        # Create and log classification reports
        train_report_path = mlflow_tracker.log_classification_report(
            y_train.values, y_train_pred, label_mapping['labels'],
            filename="transformer_train_classification_report.txt"
        )
        
        val_report_path = mlflow_tracker.log_classification_report(
            y_val.values, y_val_pred, label_mapping['labels'],
            filename="transformer_val_classification_report.txt"
        )
        
        # Save model
        model_dir = "artifacts/models/transformer"
        os.makedirs(model_dir, exist_ok=True)
        model.save_model(model_dir)
        
        # Log model to MLflow (Transformer models need special handling)
        try:
            # Create a simple wrapper for MLflow logging
            import mlflow
            with mlflow.start_run(nested=True):
                mlflow.log_artifacts(model_dir, "transformer_model")
        except Exception as e:
            logger.warning(f"Could not log model to MLflow: {str(e)}")
        
        # Save model info
        model_info = {
            'model_type': 'transformer',
            'model_name': config['transformer']['name'],
            'base_model': config['transformer']['model_name'],
            'model_path': model_dir,
            'metrics': {
                'train': train_metrics,
                'validation': val_metrics
            },
            'parameters': model_params,
            'label_mapping': label_mapping
        }
        
        model_info_path = os.path.join(model_dir, "model_info.json")
        with open(model_info_path, 'w') as f:
            json.dump(model_info, f, indent=2)
        
        mlflow_tracker.log_artifact(model_info_path)
        
        # Save metrics for DVC
        metrics_output = {
            'train_accuracy': float(train_metrics['detailed_train_accuracy']),
            'train_f1_weighted': float(train_metrics['detailed_train_f1_weighted']),
            'train_f1_macro': float(train_metrics['detailed_train_f1_macro']),
            'val_accuracy': float(val_metrics['detailed_val_accuracy']),
            'val_f1_weighted': float(val_metrics['detailed_val_f1_weighted']),
            'val_f1_macro': float(val_metrics['detailed_val_f1_macro']),
        }
        
        # Add training-specific metrics if available
        if 'train_result' in training_results:
            train_result = training_results['train_result']
            if hasattr(train_result, 'training_loss'):
                metrics_output['final_training_loss'] = float(train_result.training_loss)
        
        metrics_path = "artifacts/metrics/transformer_metrics.json"
        os.makedirs(os.path.dirname(metrics_path), exist_ok=True)
        with open(metrics_path, 'w') as f:
            json.dump(metrics_output, f, indent=2)
        
        # End MLflow run
        mlflow_tracker.end_run()
        
        # Log final results
        logger.info("Transformer training completed successfully!")
        logger.info(f"Model saved to: {model_dir}")
        logger.info(f"Final validation F1-weighted: {val_metrics['detailed_val_f1_weighted']:.4f}")
        logger.info(f"Final validation accuracy: {val_metrics['detailed_val_accuracy']:.4f}")
        
        # Log artifacts created
        logger.info("\nArtifacts created:")
        logger.info(f"  - Model: {model_dir}")
        logger.info(f"  - Model info: {model_info_path}")
        logger.info(f"  - Metrics: {metrics_path}")
        logger.info(f"  - Train confusion matrix: {train_cm_path}")
        logger.info(f"  - Validation confusion matrix: {val_cm_path}")
        logger.info(f"  - Train classification report: {train_report_path}")
        logger.info(f"  - Validation classification report: {val_report_path}")
        
        # Test attention weights on a sample (for interpretability)
        try:
            sample_text = X_train.iloc[0]
            attention_info = model.get_attention_weights(sample_text)
            logger.info(f"\nSample attention analysis completed for: {sample_text[:100]}...")
            logger.info(f"Prediction: {label_mapping['id_to_label'][attention_info['prediction']]}")
        except Exception as e:
            logger.warning(f"Could not perform attention analysis: {str(e)}")
        
    except Exception as e:
        logger.error(f"Error in Transformer training: {str(e)}")
        # End MLflow run on error
        try:
            mlflow_tracker.end_run()
        except:
            pass
        raise


if __name__ == "__main__":
    main()