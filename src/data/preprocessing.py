"""
Utility functions for data preprocessing and text cleaning
"""

import re
import string
import pandas as pd
import numpy as np
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)


class TextPreprocessor:
    """Text preprocessing utilities for ticket classification"""
    
    def __init__(self, config: dict):
        self.config = config.get('preprocessing', {}).get('text_cleaning', {})
        
    def clean_text(self, text: str) -> str:
        """Clean and preprocess text data"""
        if pd.isna(text) or not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        if self.config.get('lowercase', True):
            text = text.lower()
        
        # Remove URLs
        if self.config.get('remove_urls', True):
            text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
        # Remove email addresses
        if self.config.get('remove_emails', True):
            text = re.sub(r'\S+@\S+', '', text)
        
        # Remove special characters (keep alphanumeric and spaces)
        if self.config.get('remove_special_chars', True):
            text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
        
        # Remove extra whitespace
        if self.config.get('remove_extra_whitespace', True):
            text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def preprocess_dataframe(self, df: pd.DataFrame, text_column: str) -> pd.DataFrame:
        """Preprocess text column in dataframe"""
        logger.info(f"Preprocessing text in column: {text_column}")
        
        df = df.copy()
        df[text_column] = df[text_column].apply(self.clean_text)
        
        # Remove empty texts
        initial_count = len(df)
        df = df[df[text_column].str.len() > 0]
        final_count = len(df)
        
        if initial_count != final_count:
            logger.info(f"Removed {initial_count - final_count} empty texts")
        
        return df


def load_and_validate_data(file_path: str, text_column: str, target_column: str) -> pd.DataFrame:
    """Load and validate dataset"""
    logger.info(f"Loading data from: {file_path}")
    
    try:
        df = pd.read_csv(file_path)
        logger.info(f"Loaded dataset with shape: {df.shape}")
        
        # Validate required columns
        if text_column not in df.columns:
            raise ValueError(f"Text column '{text_column}' not found in dataset")
        if target_column not in df.columns:
            raise ValueError(f"Target column '{target_column}' not found in dataset")
        
        # Check for missing values
        text_missing = df[text_column].isna().sum()
        target_missing = df[target_column].isna().sum()
        
        if text_missing > 0:
            logger.warning(f"Found {text_missing} missing values in text column")
        if target_missing > 0:
            logger.warning(f"Found {target_missing} missing values in target column")
        
        # Remove rows with missing values
        df = df.dropna(subset=[text_column, target_column])
        logger.info(f"Dataset shape after removing missing values: {df.shape}")
        
        # Class distribution
        class_counts = df[target_column].value_counts()
        logger.info(f"Class distribution:\n{class_counts}")
        
        return df
        
    except Exception as e:
        logger.error(f"Error loading data: {str(e)}")
        raise


def create_train_val_test_split(
    X: pd.Series, 
    y: pd.Series, 
    test_size: float = 0.2, 
    val_size: float = 0.1, 
    random_state: int = 42
) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series, pd.Series, pd.Series]:
    """Create train/validation/test splits"""
    from sklearn.model_selection import train_test_split
    
    # First split: train+val vs test
    X_temp, X_test, y_temp, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    
    # Second split: train vs val
    val_size_adjusted = val_size / (1 - test_size)  # Adjust val_size for remaining data
    X_train, X_val, y_train, y_val = train_test_split(
        X_temp, y_temp, test_size=val_size_adjusted, random_state=random_state, stratify=y_temp
    )
    
    logger.info(f"Data splits - Train: {len(X_train)}, Val: {len(X_val)}, Test: {len(X_test)}")
    
    return X_train, X_val, X_test, y_train, y_val, y_test