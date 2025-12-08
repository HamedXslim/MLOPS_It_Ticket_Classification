"""
Data preparation script for CallCenterAI
Prepares and splits the dataset for training
"""

import os
import sys
import pandas as pd
import json

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.utils.config_utils import load_config, validate_config, create_directories
from src.utils.logging_utils import setup_logging, log_experiment_info
from src.data.preprocessing import TextPreprocessor, load_and_validate_data, create_train_val_test_split


def main():
    """Main function for data preparation"""
    
    # Load configuration
    config = load_config()
    validate_config(config)
    create_directories(config)
    
    # Set up logging
    logger = setup_logging(config)
    log_experiment_info(logger, config)
    
    logger.info("Starting data preparation...")
    
    try:
        # Load and validate data
        dataset_config = config['dataset']
        df = load_and_validate_data(
            file_path=dataset_config['file_path'],
            text_column=dataset_config['text_column'],
            target_column=dataset_config['target_column']
        )
        
        logger.info(f"Loaded dataset with {len(df)} samples")
        logger.info(f"Classes: {sorted(df[dataset_config['target_column']].unique().tolist())}")
        
        # Text preprocessing
        preprocessor = TextPreprocessor(config)
        df_processed = preprocessor.preprocess_dataframe(df, dataset_config['text_column'])
        
        logger.info(f"Processed dataset has {len(df_processed)} samples")
        
        # Create train/validation/test splits
        X = df_processed[dataset_config['text_column']]
        y = df_processed[dataset_config['target_column']]
        
        X_train, X_val, X_test, y_train, y_val, y_test = create_train_val_test_split(
            X, y,
            test_size=dataset_config.get('test_size', 0.2),
            val_size=dataset_config.get('validation_size', 0.1),
            random_state=dataset_config.get('random_state', 42)
        )
        
        # Create label mapping
        unique_labels = sorted(y.unique().tolist())
        label_mapping = {
            'labels': unique_labels,
            'label_to_id': {label: idx for idx, label in enumerate(unique_labels)},
            'id_to_label': {idx: label for idx, label in enumerate(unique_labels)},
            'num_labels': len(unique_labels)
        }
        
        # Save processed data
        output_dir = "data/processed"
        os.makedirs(output_dir, exist_ok=True)
        
        # Save train set
        train_df = pd.DataFrame({
            dataset_config['text_column']: X_train,
            dataset_config['target_column']: y_train
        })
        train_df.to_csv(os.path.join(output_dir, 'train.csv'), index=False)
        
        # Save validation set
        val_df = pd.DataFrame({
            dataset_config['text_column']: X_val,
            dataset_config['target_column']: y_val
        })
        val_df.to_csv(os.path.join(output_dir, 'val.csv'), index=False)
        
        # Save test set
        test_df = pd.DataFrame({
            dataset_config['text_column']: X_test,
            dataset_config['target_column']: y_test
        })
        test_df.to_csv(os.path.join(output_dir, 'test.csv'), index=False)
        
        # Save label mapping
        with open(os.path.join(output_dir, 'label_mapping.json'), 'w') as f:
            json.dump(label_mapping, f, indent=2)
        
        # Log statistics
        logger.info("Data preparation completed successfully!")
        logger.info(f"Training set: {len(train_df)} samples")
        logger.info(f"Validation set: {len(val_df)} samples")
        logger.info(f"Test set: {len(test_df)} samples")
        logger.info(f"Number of classes: {len(unique_labels)}")
        logger.info(f"Classes: {unique_labels}")
        
        # Log class distribution for each split
        logger.info("\nClass distribution in training set:")
        train_dist = train_df[dataset_config['target_column']].value_counts().sort_index()
        for label, count in train_dist.items():
            logger.info(f"  {label}: {count} ({count/len(train_df)*100:.1f}%)")
        
        logger.info("\nClass distribution in validation set:")
        val_dist = val_df[dataset_config['target_column']].value_counts().sort_index()
        for label, count in val_dist.items():
            logger.info(f"  {label}: {count} ({count/len(val_df)*100:.1f}%)")
        
        logger.info("\nClass distribution in test set:")
        test_dist = test_df[dataset_config['target_column']].value_counts().sort_index()
        for label, count in test_dist.items():
            logger.info(f"  {label}: {count} ({count/len(test_df)*100:.1f}%)")
        
        logger.info("\nData saved to:")
        logger.info(f"  - Training: {os.path.join(output_dir, 'train.csv')}")
        logger.info(f"  - Validation: {os.path.join(output_dir, 'val.csv')}")
        logger.info(f"  - Test: {os.path.join(output_dir, 'test.csv')}")
        logger.info(f"  - Label mapping: {os.path.join(output_dir, 'label_mapping.json')}")
        
    except Exception as e:
        logger.error(f"Error in data preparation: {str(e)}")
        raise


if __name__ == "__main__":
    main()