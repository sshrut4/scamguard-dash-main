"""
Quick test script to verify server functionality
"""

import requests
import json

BASE_URL = "http://localhost:8001"

def test_health():
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Health check: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

def test_register():
    try:
        user_data = {
            "username": "newuser",
            "password": "newpass123",
            "email": "newuser@example.com",
            "full_name": "New Test User"
        }
        response = requests.post(f"{BASE_URL}/users/register", json=user_data)
        print(f"Register: {response.status_code}")
        if response.status_code in [200, 400]:  # 400 might be user exists
            print(f"Response: {response.json()}")
            return True
    except Exception as e:
        print(f"Register failed: {e}")
        return False

def test_login():
    try:
        # Try with existing test user first
        login_data = {
            "username": "testuser",
            "password": "user123"
        }
        response = requests.post(f"{BASE_URL}/users/login", json=login_data)
        print(f"Login (testuser): {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Login successful: {data['user']['username']}")
            return data['access_token']
        else:
            print(f"Login response: {response.text}")
    except Exception as e:
        print(f"Login failed: {e}")
    return None

def test_admin_login():
    try:
        admin_data = {
            "username": "admin",
            "password": "admin123"
        }
        response = requests.post(f"{BASE_URL}/users/login", json=admin_data)
        print(f"Admin Login: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Admin login successful: {data['user']['role']}")
            return data['access_token']
        else:
            print(f"Admin login failed: {response.json()}")
    except Exception as e:
        print(f"Admin login failed: {e}")
    return None

def test_text_upload(token):
    try:
        headers = {"Authorization": f"Bearer {token}"}
        upload_data = {
            "title": "Test Suspicious Text",
            "description": "Testing fraud detection",
            "text_content": "Click here to win $1000000! Send your bank details now!"
        }
        response = requests.post(f"{BASE_URL}/users/upload/text", json=upload_data, headers=headers)
        print(f"Text Upload: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Upload successful: {data['message']}")
            print(f"ML Prediction: {data.get('ml_result', {}).get('prediction', 'N/A')}")
            return True
    except Exception as e:
        print(f"Text upload failed: {e}")
    return False

def test_admin_stats(admin_token):
    try:
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/admin/dashboard/stats", headers=headers)
        print(f"Admin Stats: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Total uploads: {data.get('total_uploads', 0)}")
            print(f"Total users: {data.get('total_users', 0)}")
            return True
    except Exception as e:
        print(f"Admin stats failed: {e}")
    return False

if __name__ == "__main__":
    print("Testing Fraud Detection Server...")
    print("=" * 40)
    
    # Test health
    if not test_health():
        print("Server not responding!")
        exit(1)
    
    # Test user registration
    test_register()
    
    # Test user login
    user_token = test_login()
    if user_token:
        # Test text upload
        test_text_upload(user_token)
    
    # Test admin login
    admin_token = test_admin_login()
    if admin_token:
        # Test admin stats
        test_admin_stats(admin_token)
    
    print("=" * 40)
    print("Testing complete!")
