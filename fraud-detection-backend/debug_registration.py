"""
Debug registration issues step by step
"""
import requests
import json

def test_registration_detailed():
    base_url = "http://localhost:8001"
    
    print("=== Testing Registration Debug ===")
    
    # Test 1: Check server is running
    try:
        health_response = requests.get(f"{base_url}/health")
        print(f"✅ Server health: {health_response.status_code}")
    except Exception as e:
        print(f"❌ Server not reachable: {e}")
        return
    
    # Test 2: Try registration with exact frontend format
    test_user = {
        "username": "debuguser",
        "password": "debugpass123",
        "email": "debuguser@example.com",
        "full_name": "debuguser"
    }
    
    print(f"Attempting registration with: {test_user}")
    
    try:
        response = requests.post(
            f"{base_url}/users/register",
            headers={'Content-Type': 'application/json'},
            json=test_user
        )
        
        print(f"Registration response status: {response.status_code}")
        print(f"Registration response headers: {dict(response.headers)}")
        print(f"Registration response text: {response.text}")
        
        if response.status_code == 200:
            print("✅ Registration successful!")
            
            # Test login immediately
            login_data = {
                "username": "debuguser",
                "password": "debugpass123"
            }
            
            login_response = requests.post(
                f"{base_url}/users/login",
                headers={'Content-Type': 'application/json'},
                json=login_data
            )
            
            print(f"Login response status: {login_response.status_code}")
            print(f"Login response: {login_response.text}")
            
        else:
            print(f"❌ Registration failed")
            try:
                error_data = response.json()
                print(f"Error details: {error_data}")
            except:
                print("Could not parse error response as JSON")
                
    except Exception as e:
        print(f"❌ Registration request failed: {e}")

if __name__ == "__main__":
    test_registration_detailed()
