"""
Tests for data preprocessing module
"""

import pytest
import pandas as pd
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.data.preprocessing import TextPreprocessor, load_and_validate_data, create_train_val_test_split


class TestTextPreprocessor:
    """Test TextPreprocessor class"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.config = {
            'preprocessing': {
                'text_cleaning': {
                    'lowercase': True,
                    'remove_urls': True,
                    'remove_emails': True,
                    'remove_special_chars': True,
                    'remove_extra_whitespace': True
                }
            }
        }
        self.preprocessor = TextPreprocessor(self.config)
    
    def test_clean_text_basic(self):
        """Test basic text cleaning"""
        text = "Hello World! This is a TEST."
        result = self.preprocessor.clean_text(text)
        expected = "hello world this is a test"
        assert result == expected
    
    def test_clean_text_urls(self):
        """Test URL removal"""
        text = "Check this link: https://example.com for more info"
        result = self.preprocessor.clean_text(text)
        assert "https://example.com" not in result
        assert "check this link" in result
    
    def test_clean_text_emails(self):
        """Test email removal"""
        text = "Contact us at support@example.com for help"
        result = self.preprocessor.clean_text(text)
        assert "support@example.com" not in result
        assert "contact us at" in result
    
    def test_clean_text_special_chars(self):
        """Test special character removal"""
        text = "Hello! @#$%^&*() World!!!"
        result = self.preprocessor.clean_text(text)
        expected = "hello world"
        assert result == expected
    
    def test_clean_text_empty(self):
        """Test empty text handling"""
        assert self.preprocessor.clean_text("") == ""
        assert self.preprocessor.clean_text(None) == ""
        assert self.preprocessor.clean_text("   ") == ""
    
    def test_preprocess_dataframe(self):
        """Test dataframe preprocessing"""
        df = pd.DataFrame({
            'text': [
                "Hello World!",
                "Visit https://example.com",
                "Email: test@test.com",
                "",
                "Normal text here"
            ]
        })
        
        result_df = self.preprocessor.preprocess_dataframe(df, 'text')
        
        # Should remove empty texts
        assert len(result_df) == 4
        assert "hello world" in result_df['text'].values
        assert "normal text here" in result_df['text'].values


def test_create_train_val_test_split():
    """Test data splitting function"""
    # Create sample data
    X = pd.Series([f"text_{i}" for i in range(100)])
    y = pd.Series([f"class_{i%3}" for i in range(100)])  # 3 classes
    
    X_train, X_val, X_test, y_train, y_val, y_test = create_train_val_test_split(
        X, y, test_size=0.2, val_size=0.1, random_state=42
    )
    
    # Check sizes
    assert len(X_train) == 70  # 70% for training
    assert len(X_val) == 10    # 10% for validation  
    assert len(X_test) == 20   # 20% for test
    
    # Check no overlap
    train_indices = X_train.index
    val_indices = X_val.index
    test_indices = X_test.index
    
    assert len(set(train_indices) & set(val_indices)) == 0
    assert len(set(train_indices) & set(test_indices)) == 0
    assert len(set(val_indices) & set(test_indices)) == 0


if __name__ == "__main__":
    pytest.main([__file__])