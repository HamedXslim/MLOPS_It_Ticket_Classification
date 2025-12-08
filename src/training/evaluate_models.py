"""
Model evaluation and comparison script
"""

import os
import sys
import pandas as pd
import json
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.utils.config_utils import load_config, validate_config, create_directories
from src.utils.logging_utils import setup_logging, log_experiment_info
from src.models.tfidf_svm import TfidfSVMModel
from src.models.transformer import TransformerModel


def load_test_data(config):
    """Load test data"""
    
    dataset_config = config['dataset']
    
    # Load test data
    test_df = pd.read_csv('data/processed/test.csv')
    X_test = test_df[dataset_config['text_column']]
    y_test = test_df[dataset_config['target_column']]
    
    # Load label mapping
    with open('data/processed/label_mapping.json', 'r') as f:
        label_mapping = json.load(f)
    
    return X_test, y_test, label_mapping


def evaluate_model(model, X_test, y_test, model_name):
    """Evaluate a single model"""
    
    # Make predictions
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)
    
    # Calculate metrics
    accuracy = accuracy_score(y_test, y_pred)
    precision_macro, recall_macro, f1_macro, _ = precision_recall_fscore_support(
        y_test, y_pred, average='macro'
    )
    precision_weighted, recall_weighted, f1_weighted, _ = precision_recall_fscore_support(
        y_test, y_pred, average='weighted'
    )
    
    metrics = {
        'model_name': model_name,
        'accuracy': float(accuracy),
        'precision_macro': float(precision_macro),
        'recall_macro': float(recall_macro),
        'f1_macro': float(f1_macro),
        'precision_weighted': float(precision_weighted),
        'recall_weighted': float(recall_weighted),
        'f1_weighted': float(f1_weighted),
    }
    
    return metrics, y_pred, y_proba


def create_comparison_plots(models_results, label_mapping, output_dir):
    """Create comparison plots"""
    
    # Extract metrics for comparison
    model_names = []
    accuracies = []
    f1_macros = []
    f1_weighteds = []
    
    for result in models_results:
        model_names.append(result['metrics']['model_name'])
        accuracies.append(result['metrics']['accuracy'])
        f1_macros.append(result['metrics']['f1_macro'])
        f1_weighteds.append(result['metrics']['f1_weighted'])
    
    # Create comparison plot
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    # Accuracy comparison
    axes[0].bar(model_names, accuracies, color=['skyblue', 'lightcoral'])
    axes[0].set_title('Model Accuracy Comparison')
    axes[0].set_ylabel('Accuracy')
    axes[0].set_ylim(0, 1)
    for i, v in enumerate(accuracies):
        axes[0].text(i, v + 0.01, f'{v:.3f}', ha='center', va='bottom')
    
    # F1 Macro comparison
    axes[1].bar(model_names, f1_macros, color=['skyblue', 'lightcoral'])
    axes[1].set_title('Model F1-Macro Comparison')
    axes[1].set_ylabel('F1-Macro')
    axes[1].set_ylim(0, 1)
    for i, v in enumerate(f1_macros):
        axes[1].text(i, v + 0.01, f'{v:.3f}', ha='center', va='bottom')
    
    # F1 Weighted comparison
    axes[2].bar(model_names, f1_weighteds, color=['skyblue', 'lightcoral'])
    axes[2].set_title('Model F1-Weighted Comparison')
    axes[2].set_ylabel('F1-Weighted')
    axes[2].set_ylim(0, 1)
    for i, v in enumerate(f1_weighteds):
        axes[2].text(i, v + 0.01, f'{v:.3f}', ha='center', va='bottom')
    
    plt.tight_layout()
    
    # Save plot
    comparison_plot_path = os.path.join(output_dir, 'model_comparison.png')
    plt.savefig(comparison_plot_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    return comparison_plot_path


def create_confusion_matrices_plot(models_results, label_mapping, output_dir):
    """Create side-by-side confusion matrices"""
    
    fig, axes = plt.subplots(1, len(models_results), figsize=(8 * len(models_results), 6))
    
    if len(models_results) == 1:
        axes = [axes]
    
    for i, result in enumerate(models_results):
        y_true = result['y_true']
        y_pred = result['y_pred']
        model_name = result['metrics']['model_name']
        
        # Create confusion matrix
        cm = confusion_matrix(y_true, y_pred, labels=label_mapping['labels'])
        
        # Plot
        sns.heatmap(
            cm, 
            annot=True, 
            fmt='d', 
            cmap='Blues',
            xticklabels=label_mapping['labels'],
            yticklabels=label_mapping['labels'],
            ax=axes[i]
        )
        axes[i].set_title(f'{model_name} - Test Confusion Matrix')
        axes[i].set_xlabel('Predicted')
        axes[i].set_ylabel('Actual')
        axes[i].tick_params(axis='x', rotation=45)
        axes[i].tick_params(axis='y', rotation=0)
    
    plt.tight_layout()
    
    # Save plot
    cm_plot_path = os.path.join(output_dir, 'test_confusion_matrices.png')
    plt.savefig(cm_plot_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    return cm_plot_path


def determine_best_model(models_results):
    """Determine the best model based on F1-weighted score"""
    
    best_model = None
    best_f1_weighted = 0
    
    for result in models_results:
        f1_weighted = result['metrics']['f1_weighted']
        if f1_weighted > best_f1_weighted:
            best_f1_weighted = f1_weighted
            best_model = result
    
    return best_model


def main():
    """Main function for model evaluation"""
    
    # Load configuration
    config = load_config()
    validate_config(config)
    create_directories(config)
    
    # Set up logging
    logger = setup_logging(config)
    log_experiment_info(logger, config)
    
    logger.info("Starting model evaluation...")
    
    try:
        # Load test data
        X_test, y_test, label_mapping = load_test_data(config)
        
        logger.info(f"Test data: {len(X_test)} samples")
        logger.info(f"Number of classes: {label_mapping['num_labels']}")
        
        models_results = []
        
        # Evaluate TF-IDF + SVM model
        logger.info("Evaluating TF-IDF + SVM model...")
        
        try:
            tfidf_svm_model = TfidfSVMModel(config)
            tfidf_svm_model.load_model("artifacts/models/tfidf_svm/model.pkl")
            
            tfidf_metrics, tfidf_pred, tfidf_proba = evaluate_model(
                tfidf_svm_model, X_test, y_test, "TF-IDF + SVM"
            )
            
            models_results.append({
                'model_type': 'tfidf_svm',
                'metrics': tfidf_metrics,
                'y_true': y_test.values,
                'y_pred': tfidf_pred,
                'y_proba': tfidf_proba
            })
            
            logger.info(f"TF-IDF + SVM - F1-weighted: {tfidf_metrics['f1_weighted']:.4f}")
            
        except Exception as e:
            logger.error(f"Error evaluating TF-IDF + SVM model: {str(e)}")
        
        # Evaluate Transformer model
        logger.info("Evaluating Transformer model...")
        
        try:
            transformer_model = TransformerModel(config)
            transformer_model.load_model("artifacts/models/transformer")
            
            transformer_metrics, transformer_pred, transformer_proba = evaluate_model(
                transformer_model, X_test, y_test, "Transformer (DistilBERT)"
            )
            
            models_results.append({
                'model_type': 'transformer',
                'metrics': transformer_metrics,
                'y_true': y_test.values,
                'y_pred': transformer_pred,
                'y_proba': transformer_proba
            })
            
            logger.info(f"Transformer - F1-weighted: {transformer_metrics['f1_weighted']:.4f}")
            
        except Exception as e:
            logger.error(f"Error evaluating Transformer model: {str(e)}")
        
        if not models_results:
            raise ValueError("No models were successfully evaluated")
        
        # Create output directory
        output_dir = "artifacts/evaluation"
        os.makedirs(output_dir, exist_ok=True)
        
        # Create comparison plots
        comparison_plot_path = create_comparison_plots(models_results, label_mapping, output_dir)
        logger.info(f"Created comparison plot: {comparison_plot_path}")
        
        # Create confusion matrices plot
        cm_plot_path = create_confusion_matrices_plot(models_results, label_mapping, output_dir)
        logger.info(f"Created confusion matrices plot: {cm_plot_path}")
        
        # Determine best model
        best_model_result = determine_best_model(models_results)
        
        # Save comparison report
        comparison_report = {
            'timestamp': pd.Timestamp.now().isoformat(),
            'test_samples': len(X_test),
            'num_classes': label_mapping['num_labels'],
            'models': [result['metrics'] for result in models_results],
            'best_model': best_model_result['metrics'],
            'class_distribution': y_test.value_counts().to_dict()
        }
        
        comparison_report_path = os.path.join(output_dir, 'comparison_report.json')
        with open(comparison_report_path, 'w') as f:
            json.dump(comparison_report, f, indent=2)
        
        # Save best model info
        best_model_info = {
            'model_type': best_model_result['model_type'],
            'model_name': best_model_result['metrics']['model_name'],
            'test_metrics': best_model_result['metrics'],
            'model_path': f"artifacts/models/{best_model_result['model_type']}"
        }
        
        best_model_path = os.path.join(output_dir, 'best_model.json')
        with open(best_model_path, 'w') as f:
            json.dump(best_model_info, f, indent=2)
        
        # Save evaluation metrics for DVC
        evaluation_metrics = {
            'best_model_type': best_model_result['model_type'],
            'best_model_f1_weighted': float(best_model_result['metrics']['f1_weighted']),
            'best_model_accuracy': float(best_model_result['metrics']['accuracy']),
            'models_count': len(models_results)
        }
        
        # Add individual model metrics
        for result in models_results:
            model_type = result['model_type']
            metrics = result['metrics']
            evaluation_metrics[f'{model_type}_accuracy'] = float(metrics['accuracy'])
            evaluation_metrics[f'{model_type}_f1_weighted'] = float(metrics['f1_weighted'])
            evaluation_metrics[f'{model_type}_f1_macro'] = float(metrics['f1_macro'])
        
        evaluation_metrics_path = "artifacts/metrics/evaluation_metrics.json"
        os.makedirs(os.path.dirname(evaluation_metrics_path), exist_ok=True)
        with open(evaluation_metrics_path, 'w') as f:
            json.dump(evaluation_metrics, f, indent=2)
        
        # Log detailed results
        logger.info("\n" + "="*80)
        logger.info("MODEL EVALUATION RESULTS")
        logger.info("="*80)
        
        for result in models_results:
            metrics = result['metrics']
            logger.info(f"\n{metrics['model_name']}:")
            logger.info(f"  Accuracy:           {metrics['accuracy']:.4f}")
            logger.info(f"  Precision (macro):  {metrics['precision_macro']:.4f}")
            logger.info(f"  Recall (macro):     {metrics['recall_macro']:.4f}")
            logger.info(f"  F1-score (macro):   {metrics['f1_macro']:.4f}")
            logger.info(f"  Precision (weighted): {metrics['precision_weighted']:.4f}")
            logger.info(f"  Recall (weighted):    {metrics['recall_weighted']:.4f}")
            logger.info(f"  F1-score (weighted):  {metrics['f1_weighted']:.4f}")
        
        logger.info(f"\n🏆 BEST MODEL: {best_model_result['metrics']['model_name']}")
        logger.info(f"   F1-weighted: {best_model_result['metrics']['f1_weighted']:.4f}")
        logger.info(f"   Accuracy: {best_model_result['metrics']['accuracy']:.4f}")
        
        logger.info("\nFiles created:")
        logger.info(f"  - Comparison report: {comparison_report_path}")
        logger.info(f"  - Best model info: {best_model_path}")
        logger.info(f"  - Evaluation metrics: {evaluation_metrics_path}")
        logger.info(f"  - Comparison plot: {comparison_plot_path}")
        logger.info(f"  - Confusion matrices: {cm_plot_path}")
        
        logger.info("\nModel evaluation completed successfully!")
        
    except Exception as e:
        logger.error(f"Error in model evaluation: {str(e)}")
        raise


if __name__ == "__main__":
    main()