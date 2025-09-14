"""
Test if the registration button click is working by simulating the exact request
"""
import requests
import json
import time

def simulate_button_click():
    base_url = "http://localhost:8001"
    
    print("=== Simulating Register Button Click ===")
    
    # Test with exact same data that frontend would send
    registration_data = {
        "username": "testuser123",
        "password": "testpass123",
        "email": "testuser123@example.com",
        "full_name": "testuser123"
    }
    
    print(f"Sending registration request with data: {registration_data}")
    
    try:
        # Make the exact same request the frontend button would make
        response = requests.post(
            f"{base_url}/users/register",
            headers={
                'Content-Type': 'application/json',
            },
            json=registration_data,
            timeout=10
        )
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print(f"Response Body: {response.text}")
        
        if response.status_code == 200:
            print("✅ Registration would work from frontend!")
        elif response.status_code == 400:
            print("⚠️ User might already exist - try different username")
        else:
            print(f"❌ Registration failed with status {response.status_code}")
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out - server might be slow")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server - is it running on port 8001?")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    simulate_button_click()
