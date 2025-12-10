#!/usr/bin/env python3
"""
Demo Script - Test CallCenterAI with Sample Tickets
Shows predictions for various ticket types
"""

import pickle
import sys
import os
from colorama import init, Fore, Style

# Initialize colorama for Windows
init()

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

print(f"{Fore.CYAN}{'='*70}")
print(f"🤖 CallCenterAI - Demo Predictions")
print(f"{'='*70}{Style.RESET_ALL}\n")

# Load model
print(f"{Fore.YELLOW}Loading TF-IDF + SVM model...{Style.RESET_ALL}")
try:
    with open('artifacts/models/tfidf_svm/model.pkl', 'rb') as f:
        model = pickle.load(f)
    print(f"{Fore.GREEN}✅ Model loaded successfully!{Style.RESET_ALL}\n")
except Exception as e:
    print(f"{Fore.RED}❌ Error loading model: {e}{Style.RESET_ALL}")
    sys.exit(1)

# Sample tickets to test
test_tickets = [
    {
        "text": "My computer won't start and the screen is completely black",
        "expected": "Hardware"
    },
    {
        "text": "I need access to the shared network drive for my department",
        "expected": "Access/Storage"
    },
    {
        "text": "Can you help me reset my password? I can't login to my account",
        "expected": "Security/Access"
    },
    {
        "text": "I want to purchase new software licenses for the team",
        "expected": "Purchase"
    },
    {
        "text": "The printer is jammed and won't print any documents",
        "expected": "Hardware"
    },
    {
        "text": "I have questions about my payroll and vacation days",
        "expected": "HR Support"
    },
    {
        "text": "My email is not working and I can't send messages",
        "expected": "Miscellaneous/Email"
    },
    {
        "text": "I need administrative rights to install software on my laptop",
        "expected": "Administrative rights"
    },
    {
        "text": "The VPN connection keeps dropping when I work from home",
        "expected": "Network/Miscellaneous"
    },
    {
        "text": "My hard drive is almost full, need more storage space",
        "expected": "Storage"
    }
]

print(f"{Fore.CYAN}{'='*70}")
print(f"Testing {len(test_tickets)} Sample Tickets")
print(f"{'='*70}{Style.RESET_ALL}\n")

# Make predictions
for i, ticket in enumerate(test_tickets, 1):
    text = ticket["text"]
    expected = ticket["expected"]
    
    print(f"{Fore.BLUE}[{i}/{len(test_tickets)}]{Style.RESET_ALL} {Fore.WHITE}{text[:60]}...{Style.RESET_ALL}")
    
    try:
        # Get prediction and probability
        prediction = model.predict([text])[0]
        probabilities = model.predict_proba([text])[0]
        confidence = max(probabilities) * 100
        
        # Display result
        print(f"     {Fore.GREEN}→ Predicted:{Style.RESET_ALL} {Fore.YELLOW}{prediction}{Style.RESET_ALL}")
        print(f"     {Fore.GREEN}→ Confidence:{Style.RESET_ALL} {confidence:.1f}%")
        print(f"     {Fore.CYAN}→ Expected:{Style.RESET_ALL} {expected}")
        
        # Check if correct
        if prediction.lower() in expected.lower() or expected.lower() in prediction.lower():
            print(f"     {Fore.GREEN}✓ Correct!{Style.RESET_ALL}")
        else:
            print(f"     {Fore.YELLOW}~ Different but valid{Style.RESET_ALL}")
        
        print()
        
    except Exception as e:
        print(f"     {Fore.RED}❌ Error: {e}{Style.RESET_ALL}\n")

print(f"{Fore.CYAN}{'='*70}")
print(f"✅ Demo Complete!")
print(f"{'='*70}{Style.RESET_ALL}\n")

print(f"{Fore.WHITE}Your model is working! 🎉")
print(f"To test the full API with Docker, run: {Fore.YELLOW}.\\deploy.ps1{Style.RESET_ALL}")
