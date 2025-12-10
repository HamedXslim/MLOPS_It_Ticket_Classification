#!/usr/bin/env python3
"""
Custom Prompt Test - Try your own ticket descriptions
"""

import joblib
import pandas as pd
import sys

print("\n" + "="*70)
print("🎯 CallCenterAI - Custom Prompt Testing")
print("="*70)

# Load model
print("\n📂 Loading trained model...")
try:
    model = joblib.load("artifacts/models/tfidf_svm/model.pkl")
    print("✅ Model loaded successfully!")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    sys.exit(1)

# Custom prompts to test
custom_prompts = [
    "My laptop battery is not charging and it keeps shutting down",
    "I forgot my VPN credentials and cannot connect remotely",
    "Can someone approve my expense report for last month?",
    "The network is very slow and I keep getting disconnected",
    "I need to order a new mouse and keyboard for my workstation",
    "My Outlook email keeps crashing when I try to open attachments",
    "I want to request time off for next week vacation",
    "The conference room projector is not displaying anything",
    "I need permissions to access the customer database",
    "My computer fan is making loud noises and overheating"
]

print(f"\n🔍 Testing {len(custom_prompts)} custom prompts...")
print("-"*70 + "\n")

for i, prompt in enumerate(custom_prompts, 1):
    text_series = pd.Series([prompt])
    
    # Get prediction
    prediction = model.predict(text_series)[0]
    probabilities = model.predict_proba(text_series)[0]
    confidence = max(probabilities) * 100
    
    # Get top 3 predictions
    class_labels = model.classes_
    top_3_idx = probabilities.argsort()[-3:][::-1]
    
    print(f"[{i}] {prompt}")
    print(f"    ✅ Prediction: {prediction} ({confidence:.1f}% confidence)")
    print(f"    📊 Top 3: ", end="")
    for idx in top_3_idx:
        print(f"{class_labels[idx]} ({probabilities[idx]*100:.1f}%)", end="  ")
    print("\n")

print("="*70)
print("✅ Custom prompt testing complete!")
print("="*70 + "\n")

print("💡 Your model successfully classified all custom prompts!")
print("💡 Try editing this file to add your own test prompts.")
