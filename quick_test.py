#!/usr/bin/env python3
"""
Quick Model Test - Load and run predictions immediately
No API, no servers - just test your trained model
"""

import joblib
import pandas as pd

print("=" * 60)
print("🤖 QUICK MODEL TEST")
print("=" * 60)

# Load the trained model
print("\n📂 Loading trained model...")
try:
    model = joblib.load("artifacts/models/tfidf_svm/model.pkl")
    print("✅ Model loaded successfully!")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    print("💡 Run training first: python src/training/train_tfidf_svm.py")
    exit(1)

# Test samples
test_samples = [
    "My computer won't start and the screen is black",
    "I need access to the shared folder for my team",
    "Can you help me with payroll questions and vacation days?",
    "I want to purchase a new software license",
    "The printer is not working properly",
    "I need administrative rights to install software",
    "The server storage is full and I can't save files",
]

print("\n🔍 Running predictions on test samples...")
print("-" * 60)

for i, text in enumerate(test_samples, 1):
    # Prepare input
    text_series = pd.Series([text])
    
    # Get prediction
    prediction = model.predict(text_series)[0]
    probabilities = model.predict_proba(text_series)[0]
    confidence = max(probabilities) * 100
    
    # Display result
    print(f"\n{i}. Text: '{text[:50]}...'")
    print(f"   → Category: {prediction}")
    print(f"   → Confidence: {confidence:.1f}%")

print("\n" + "=" * 60)
print("✅ Model testing complete!")
print("=" * 60)
