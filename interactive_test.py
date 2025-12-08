#!/usr/bin/env python3
"""
Interactive Model Test - Type your own ticket texts
"""

import joblib
import pandas as pd

print("🤖 CallCenterAI - Interactive Model Test")
print("=" * 60)

# Load model
print("Loading model...")
model = joblib.load("artifacts/models/tfidf_svm/model.pkl")
print("✅ Model ready!\n")

print("Enter ticket descriptions (type 'quit' to exit)\n")

while True:
    try:
        text = input("Ticket text: ").strip()
        
        if text.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Goodbye!")
            break
            
        if not text:
            continue
        
        # Predict
        text_series = pd.Series([text])
        prediction = model.predict(text_series)[0]
        probabilities = model.predict_proba(text_series)[0]
        confidence = max(probabilities) * 100
        
        # Show result
        print(f"  → {prediction} ({confidence:.1f}% confidence)\n")
        
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        break
    except Exception as e:
        print(f"Error: {e}\n")
