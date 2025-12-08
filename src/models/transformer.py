"""
Transformer model for ticket classification using Hugging Face
"""

import numpy as np
import pandas as pd
import torch
from transformers import (
    AutoTokenizer, AutoModelForSequenceClassification,
    TrainingArguments, Trainer, DataCollatorWithPadding
)
from datasets import Dataset
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
import logging
import os
from typing import Dict, Any, Tuple, Optional, List
import json

logger = logging.getLogger(__name__)


class TransformerModel:
    """Transformer model for text classification using Hugging Face"""
    
    def __init__(self, config: dict):
        self.config = config.get('transformer', {})
        self.model_name = self.config.get('model_name', 'distilbert-base-multilingual-cased')
        self.max_length = self.config.get('max_length', 512)
        self.training_args_config = self.config.get('training_args', {})
        
        # Initialize components
        self.tokenizer = None
        self.model = None
        self.trainer = None
        self.label_mapping = None
        self.num_labels = None
        self.is_fitted = False
        
        # Set device
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Using device: {self.device}")
        
        logger.info(f"Initialized Transformer model: {self.model_name}")
    
    def _prepare_label_mapping(self, labels: List[str]) -> Dict[str, int]:
        """Create label to ID mapping"""
        unique_labels = sorted(list(set(labels)))
        label_to_id = {label: idx for idx, label in enumerate(unique_labels)}
        id_to_label = {idx: label for label, idx in label_to_id.items()}
        
        self.label_mapping = {
            'label_to_id': label_to_id,
            'id_to_label': id_to_label
        }
        self.num_labels = len(unique_labels)
        
        logger.info(f"Created label mapping for {self.num_labels} classes")
        logger.info(f"Labels: {list(label_to_id.keys())}")
        
        return label_to_id
    
    def _initialize_model_and_tokenizer(self) -> None:
        """Initialize tokenizer and model"""
        
        # Initialize tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        logger.info(f"Loaded tokenizer: {self.model_name}")
        
        # Initialize model
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.model_name,
            num_labels=self.num_labels,
            id2label=self.label_mapping['id_to_label'],
            label2id=self.label_mapping['label_to_id']
        )
        
        # Move model to device
        self.model.to(self.device)
        logger.info(f"Loaded model: {self.model_name} with {self.num_labels} labels")
    
    def _tokenize_texts(self, texts: List[str]) -> Dict[str, torch.Tensor]:
        """Tokenize texts for the model"""
        return self.tokenizer(
            texts,
            truncation=True,
            padding=True,
            max_length=self.max_length,
            return_tensors="pt"
        )
    
    def _create_dataset(
        self, 
        texts: List[str], 
        labels: Optional[List[str]] = None
    ) -> Dataset:
        """Create Hugging Face Dataset"""
        
        # Tokenize texts
        tokenized = self.tokenizer(
            texts,
            truncation=True,
            padding=False,  # We'll pad dynamically during training
            max_length=self.max_length,
            return_tensors=None
        )
        
        # Create dataset dictionary
        dataset_dict = {
            'input_ids': tokenized['input_ids'],
            'attention_mask': tokenized['attention_mask']
        }
        
        # Add labels if provided
        if labels is not None:
            label_ids = [self.label_mapping['label_to_id'][label] for label in labels]
            dataset_dict['labels'] = label_ids
        
        return Dataset.from_dict(dataset_dict)
    
    def _compute_metrics(self, eval_pred) -> Dict[str, float]:
        """Compute metrics for evaluation"""
        predictions, labels = eval_pred
        predictions = np.argmax(predictions, axis=1)
        
        # Calculate metrics
        accuracy = accuracy_score(labels, predictions)
        precision_macro, recall_macro, f1_macro, _ = precision_recall_fscore_support(
            labels, predictions, average='macro'
        )
        precision_weighted, recall_weighted, f1_weighted, _ = precision_recall_fscore_support(
            labels, predictions, average='weighted'
        )
        
        return {
            'accuracy': accuracy,
            'f1_macro': f1_macro,
            'f1_weighted': f1_weighted,
            'precision_macro': precision_macro,
            'precision_weighted': precision_weighted,
            'recall_macro': recall_macro,
            'recall_weighted': recall_weighted,
        }
    
    def prepare_data(
        self, 
        X_train: pd.Series, 
        y_train: pd.Series,
        X_val: Optional[pd.Series] = None,
        y_val: Optional[pd.Series] = None
    ) -> Tuple[Dataset, Optional[Dataset]]:
        """Prepare data for training"""
        
        logger.info("Preparing data for transformer training...")
        
        # Convert to lists
        train_texts = X_train.tolist() if isinstance(X_train, pd.Series) else list(X_train)
        train_labels = y_train.tolist() if isinstance(y_train, pd.Series) else list(y_train)
        
        # Create label mapping
        all_labels = train_labels.copy()
        if y_val is not None:
            val_labels = y_val.tolist() if isinstance(y_val, pd.Series) else list(y_val)
            all_labels.extend(val_labels)
        
        self._prepare_label_mapping(all_labels)
        
        # Initialize model and tokenizer
        self._initialize_model_and_tokenizer()
        
        # Create datasets
        train_dataset = self._create_dataset(train_texts, train_labels)
        val_dataset = None
        
        if X_val is not None and y_val is not None:
            val_texts = X_val.tolist() if isinstance(X_val, pd.Series) else list(X_val)
            val_labels = y_val.tolist() if isinstance(y_val, pd.Series) else list(y_val)
            val_dataset = self._create_dataset(val_texts, val_labels)
        
        logger.info(f"Prepared training dataset with {len(train_dataset)} samples")
        if val_dataset:
            logger.info(f"Prepared validation dataset with {len(val_dataset)} samples")
        
        return train_dataset, val_dataset
    
    def train(
        self, 
        X_train: pd.Series, 
        y_train: pd.Series,
        X_val: Optional[pd.Series] = None,
        y_val: Optional[pd.Series] = None
    ) -> Dict[str, Any]:
        """Train the transformer model"""
        
        logger.info("[TRANSFORMER] Starting Transformer model training...")
        
        # Prepare data
        logger.info("[DATA] Preparing data for transformer training...")
        train_dataset, val_dataset = self.prepare_data(X_train, y_train, X_val, y_val)
        
        # Set up training arguments
        logger.info("[CONFIG] Setting up training configuration...")
        training_args = self._create_training_arguments()
        
        # Data collator for padding
        data_collator = DataCollatorWithPadding(
            tokenizer=self.tokenizer,
            return_tensors="pt"
        )
        
        # Create trainer
        logger.info("[TRAINER] Creating trainer...")
        self.trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            tokenizer=self.tokenizer,
            data_collator=data_collator,
            compute_metrics=self._compute_metrics,
        )
        
        # Train the model
        logger.info("[TRAINING] Starting training (this may take several minutes)...")
        train_result = self.trainer.train()
        
        self.is_fitted = True
        logger.info("[SUCCESS] Training completed")
        
        # Evaluate on training set
        logger.info("[EVAL] Evaluating on training set...")
        train_metrics = self.trainer.evaluate(train_dataset)
        train_metrics = {f"train_{k}": v for k, v in train_metrics.items()}
        
        results = {
            'train_result': train_result,
            'train_metrics': train_metrics,
            'model_params': self.get_model_params()
        }
        
        # Evaluate on validation set if provided
        if val_dataset is not None:
            logger.info("[EVAL] Evaluating on validation set...")
            val_metrics = self.trainer.evaluate(val_dataset)
            val_metrics = {f"val_{k}": v for k, v in val_metrics.items()}
            results['val_metrics'] = val_metrics
        
        return results
    
    def _create_training_arguments(self) -> TrainingArguments:
        """Create training arguments"""
        
        default_args = {
            'output_dir': './artifacts/transformer_results',
            'num_train_epochs': 3,
            'per_device_train_batch_size': 16,
            'per_device_eval_batch_size': 32,
            'warmup_steps': 500,
            'weight_decay': 0.01,
            'logging_dir': './artifacts/transformer_logs',
            'logging_steps': 100,
            'evaluation_strategy': 'epoch',
            'save_strategy': 'epoch',
            'load_best_model_at_end': True,
            'metric_for_best_model': 'f1_weighted',
            'greater_is_better': True,
            'report_to': 'none',  # We'll use MLflow instead
            'save_total_limit': 2,
            'seed': 42,
            'dataloader_pin_memory': False,  # Helps with memory issues
            'dataloader_num_workers': 0,    # Avoid multiprocessing issues
        }
        
        # Update with config
        args = {**default_args, **self.training_args_config}
        
        # Create directories
        os.makedirs(args['output_dir'], exist_ok=True)
        os.makedirs(args['logging_dir'], exist_ok=True)
        
        logger.info(f"Training arguments: {args}")
        
        return TrainingArguments(**args)
    
    def predict(self, X: pd.Series) -> np.ndarray:
        """Make predictions"""
        if not self.is_fitted:
            raise ValueError("Model must be trained before making predictions")
        
        texts = X.tolist() if isinstance(X, pd.Series) else list(X)
        
        # Create dataset
        test_dataset = self._create_dataset(texts)
        
        # Make predictions
        predictions = self.trainer.predict(test_dataset)
        predicted_labels = np.argmax(predictions.predictions, axis=1)
        
        # Convert back to label names
        label_names = [self.label_mapping['id_to_label'][label_id] for label_id in predicted_labels]
        
        return np.array(label_names)
    
    def predict_proba(self, X: pd.Series) -> np.ndarray:
        """Make probability predictions"""
        if not self.is_fitted:
            raise ValueError("Model must be trained before making predictions")
        
        texts = X.tolist() if isinstance(X, pd.Series) else list(X)
        
        # Create dataset
        test_dataset = self._create_dataset(texts)
        
        # Make predictions
        predictions = self.trainer.predict(test_dataset)
        
        # Apply softmax to get probabilities
        probabilities = torch.softmax(torch.tensor(predictions.predictions), dim=1).numpy()
        
        return probabilities
    
    def get_model_params(self) -> Dict[str, Any]:
        """Get model parameters"""
        params = {
            'model_name': self.model_name,
            'max_length': self.max_length,
            'num_labels': self.num_labels,
            'label_mapping': self.label_mapping,
        }
        
        if self.trainer:
            params.update({
                'training_args': self.trainer.args.to_dict(),
            })
        
        return params
    
    def save_model(self, model_path: str) -> None:
        """Save the trained model"""
        if not self.is_fitted:
            raise ValueError("Model must be trained before saving")
        
        os.makedirs(model_path, exist_ok=True)
        
        # Save model and tokenizer
        self.model.save_pretrained(model_path)
        self.tokenizer.save_pretrained(model_path)
        
        # Save label mapping
        with open(os.path.join(model_path, 'label_mapping.json'), 'w') as f:
            json.dump(self.label_mapping, f, indent=2)
        
        # Save config
        config = {
            'model_name': self.model_name,
            'max_length': self.max_length,
            'num_labels': self.num_labels,
        }
        with open(os.path.join(model_path, 'model_config.json'), 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Model saved to: {model_path}")
    
    def load_model(self, model_path: str) -> None:
        """Load a trained model"""
        
        # Load config
        with open(os.path.join(model_path, 'model_config.json'), 'r') as f:
            config = json.load(f)
        
        self.model_name = config['model_name']
        self.max_length = config['max_length']
        self.num_labels = config['num_labels']
        
        # Load label mapping
        with open(os.path.join(model_path, 'label_mapping.json'), 'r') as f:
            self.label_mapping = json.load(f)
        
        # Load tokenizer and model
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_path)
        self.model.to(self.device)
        
        self.is_fitted = True
        logger.info(f"Model loaded from: {model_path}")
    
    def get_attention_weights(self, text: str) -> Dict[str, Any]:
        """Get attention weights for a single text (for interpretability)"""
        if not self.is_fitted:
            raise ValueError("Model must be trained before getting attention weights")
        
        # Tokenize
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            max_length=self.max_length,
            padding=True
        )
        
        # Move to device
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Get attention weights
        with torch.no_grad():
            outputs = self.model(**inputs, output_attentions=True)
            attentions = outputs.attentions
        
        # Get tokens
        tokens = self.tokenizer.convert_ids_to_tokens(inputs['input_ids'][0])
        
        return {
            'tokens': tokens,
            'attentions': [att.cpu().numpy() for att in attentions],
            'logits': outputs.logits.cpu().numpy(),
            'prediction': torch.argmax(outputs.logits, dim=1).cpu().numpy()[0]
        }