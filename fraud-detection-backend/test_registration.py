"""
Test registration endpoint specifically
"""
import requests
import json

def test_registration():
    base_url = "http://localhost:8001"
    
    # Test registration with new user
    user_data = {
        "username": "newuser123",
        "password": "newpass123",
        "email": "newuser123@example.com",
        "full_name": "New User 123"
    }
    
    try:
        response = requests.post(f"{base_url}/users/register", json=user_data)
        print(f"Registration Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ Registration successful!")
            
            # Try to login with new user
            login_data = {
                "username": "newuser123",
                "password": "newpass123"
            }
            
            login_response = requests.post(f"{base_url}/users/login", json=login_data)
            print(f"Login Status: {login_response.status_code}")
            if login_response.status_code == 200:
                print("✅ Login with new user successful!")
                data = login_response.json()
                print(f"User role: {data['user']['role']}")
            else:
                print(f"❌ Login failed: {login_response.text}")
        
        elif response.status_code == 400:
            print("⚠️ User might already exist")
        else:
            print(f"❌ Registration failed with status {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error during registration test: {e}")

if __name__ == "__main__":
    test_registration()
