#!/usr/bin/env python3
"""
Quick API Test Script
Test your CallCenterAI API with sample requests
"""

import requests
import json
import time

API_URL = "http://localhost:8000"

def test_health():
    """Test if API is healthy"""
    print("🩺 Testing API Health...")
    try:
        response = requests.get(f"{API_URL}/health")
        result = response.json()
        print(f"✅ Status: {result['status']}")
        print(f"✅ Model Loaded: {result['model_loaded']}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_single_prediction():
    """Test single ticket prediction"""
    print("\n🔍 Testing Single Prediction...")
    
    test_tickets = [
        "My computer won't start and the screen is black",
        "I need access to the shared folder",
        "Can you help me with payroll questions?",
        "I want to purchase new software",
        "The printer is jammed and won't print"
    ]
    
    for ticket in test_tickets:
        try:
            response = requests.post(
                f"{API_URL}/predict",
                json={"text": ticket},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                confidence_pct = result['confidence'] * 100
                print(f"📝 '{ticket[:40]}...'")
                print(f"   → {result['prediction']} ({confidence_pct:.1f}% confidence)")
            else:
                print(f"❌ Error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Request failed: {e}")
        
        time.sleep(0.5)  # Small delay between requests

def test_batch_prediction():
    """Test batch prediction"""
    print("\n📋 Testing Batch Prediction...")
    
    batch_tickets = [
        "My laptop screen is flickering",
        "I forgot my password",
        "Need help with vacation request"
    ]
    
    try:
        response = requests.post(
            f"{API_URL}/predict/batch",
            json={"texts": batch_tickets},
            timeout=15
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Processed {result['total_processed']} tickets")
            print(f"⚡ Processing time: {result['processing_time_ms']:.1f}ms")
            
            for i, res in enumerate(result['results']):
                confidence_pct = res['confidence'] * 100
                print(f"   {i+1}. {res['prediction']} ({confidence_pct:.1f}%)")
        else:
            print(f"❌ Batch error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Batch request failed: {e}")

def test_get_classes():
    """Test getting available classes"""
    print("\n🏷️ Testing Available Classes...")
    try:
        response = requests.get(f"{API_URL}/classes")
        result = response.json()
        print(f"✅ Available categories ({result['total_classes']}):")
        for cls in result['classes']:
            print(f"   • {cls}")
    except Exception as e:
        print(f"❌ Classes request failed: {e}")

def main():
    """Run all API tests"""
    print("🤖 CallCenterAI API Test Suite")
    print("=" * 50)
    
    # Test health first
    if not test_health():
        print("\n❌ API is not running!")
        print("💡 Start it with: python api.py")
        return
    
    # Run all tests
    test_single_prediction()
    test_batch_prediction()
    test_get_classes()
    
    print("\n" + "=" * 50)
    print("🎉 All tests completed!")
    print("\n💡 Next steps:")
    print("   • Open http://localhost:8000/docs for interactive testing")
    print("   • Open web_interface.html for the custom UI")
    print("   • Use the API in your applications!")

if __name__ == "__main__":
    main()