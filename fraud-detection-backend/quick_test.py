"""
Quick test to check specific endpoints
"""
import requests
import json

def test_endpoints():
    base_url = "http://localhost:8001"
    
    # Test root endpoint
    try:
        response = requests.get(f"{base_url}/")
        print(f"Root endpoint: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Demo accounts: {data.get('demo_accounts', {})}")
    except Exception as e:
        print(f"Root test failed: {e}")
    
    # Test login with demo account
    try:
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        response = requests.post(f"{base_url}/users/login", json=login_data)
        print(f"Admin login: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Admin token received: {data['access_token'][:20]}...")
            print(f"Admin role: {data['user']['role']}")
            
            # Test admin stats
            headers = {"Authorization": f"Bearer {data['access_token']}"}
            stats_response = requests.get(f"{base_url}/admin/dashboard/stats", headers=headers)
            print(f"Admin stats: {stats_response.status_code}")
            if stats_response.status_code == 200:
                stats = stats_response.json()
                print(f"Total users: {stats.get('total_users', 0)}")
        else:
            print(f"Login failed: {response.text}")
    except Exception as e:
        print(f"Login test failed: {e}")

if __name__ == "__main__":
    test_endpoints()
