"""
Configuration utilities for loading and validating config files
"""

import yaml
import os
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


def load_config(config_path: str = "configs/config.yaml") -> Dict[str, Any]:
    """Load configuration from YAML file"""
    
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    try:
        with open(config_path, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)
        
        logger.info(f"Configuration loaded from: {config_path}")
        return config
        
    except yaml.YAMLError as e:
        logger.error(f"Error parsing YAML configuration: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Error loading configuration: {str(e)}")
        raise


def validate_config(config: Dict[str, Any]) -> None:
    """Validate configuration parameters"""
    
    required_sections = ['dataset', 'tfidf_svm', 'transformer', 'mlflow']
    
    for section in required_sections:
        if section not in config:
            raise ValueError(f"Missing required configuration section: {section}")
    
    # Validate dataset config
    dataset_config = config['dataset']
    required_dataset_keys = ['file_path', 'text_column', 'target_column']
    
    for key in required_dataset_keys:
        if key not in dataset_config:
            raise ValueError(f"Missing required dataset configuration: {key}")
    
    # Check if dataset file exists
    if not os.path.exists(dataset_config['file_path']):
        raise FileNotFoundError(f"Dataset file not found: {dataset_config['file_path']}")
    
    logger.info("Configuration validation passed")


def create_directories(config: Dict[str, Any]) -> None:
    """Create necessary directories based on config"""
    
    directories = [
        'artifacts/models',
        'artifacts/plots',
        'artifacts/reports',
        'artifacts/metrics',
        'artifacts/evaluation',
        'data/processed',
        'logs',
        'mlruns'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    logger.info("Created necessary directories")