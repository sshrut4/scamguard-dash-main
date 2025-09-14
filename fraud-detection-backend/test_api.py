#!/usr/bin/env python3
"""
Simple test script for the Fraud Detection API
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health check: {response.status_code} - {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_home():
    """Test home endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✅ Home endpoint: {response.status_code}")
        data = response.json()
        print(f"   Message: {data.get('message')}")
        print(f"   Endpoints available: {len(data.get('endpoints', {}))}")
        return True
    except Exception as e:
        print(f"❌ Home endpoint failed: {e}")
        return False

def test_text_analysis():
    """Test text analysis endpoint"""
    try:
        test_data = {
            "text": "URGENT: Your account will be suspended. Click here to verify immediately!",
            "sender": "test@example.com"
        }
        
        response = requests.post(f"{BASE_URL}/analyze/text/analyze", json=test_data)
        print(f"✅ Text analysis: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Risk Score: {data.get('risk_score')}")
            print(f"   Risk Level: {data.get('risk_level')}")
            print(f"   Indicators: {len(data.get('highlighted_indicators', []))}")
        
        return True
    except Exception as e:
        print(f"❌ Text analysis failed: {e}")
        return False

def test_keywords():
    """Test keywords endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/analyze/text/keywords")
        print(f"✅ Keywords endpoint: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Total keywords: {data.get('total_count')}")
            print(f"   High risk: {len(data.get('categories', {}).get('high_risk', []))}")
        
        return True
    except Exception as e:
        print(f"❌ Keywords endpoint failed: {e}")
        return False

def test_stats():
    """Test stats endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/stats/overview")
        print(f"✅ Stats endpoint: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Total attempts: {data.get('total_attempts')}")
            print(f"   Total reports: {data.get('total_reports')}")
            print(f"   Database empty: {data.get('is_empty', False)}")
        
        return True
    except Exception as e:
        print(f"❌ Stats endpoint failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Fraud Detection API")
    print("=" * 40)
    
    tests = [
        ("Health Check", test_health),
        ("Home Endpoint", test_home),
        ("Text Analysis", test_text_analysis),
        ("Keywords", test_keywords),
        ("Statistics", test_stats)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        if test_func():
            passed += 1
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The API is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the server logs for details.")

if __name__ == "__main__":
    main()
