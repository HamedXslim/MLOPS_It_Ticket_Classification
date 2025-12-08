"""
Logging configuration for the CallCenterAI project
"""

import logging
import os
from datetime import datetime


def setup_logging(config: dict) -> logging.Logger:
    """Set up logging configuration"""
    
    logging_config = config.get('logging', {})
    log_level = logging_config.get('level', 'INFO')
    log_format = logging_config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    log_file = logging_config.get('file', 'logs/training.log')
    
    # Create logs directory if it doesn't exist
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger('CallCenterAI')
    logger.info(f"Logging configured - Level: {log_level}, File: {log_file}")
    
    return logger


def log_experiment_info(logger: logging.Logger, config: dict) -> None:
    """Log experiment information"""
    logger.info("=" * 80)
    logger.info("CALLCENTERAI - PHASE 2: MODEL TRAINING")
    logger.info("=" * 80)
    logger.info(f"Timestamp: {datetime.now().isoformat()}")
    logger.info(f"Dataset: {config['dataset']['file_path']}")
    logger.info(f"Text column: {config['dataset']['text_column']}")
    logger.info(f"Target column: {config['dataset']['target_column']}")
    logger.info("=" * 80)