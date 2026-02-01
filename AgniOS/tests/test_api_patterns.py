import requests

BASE_URL = 'http://127.0.0.1:5000/api'

def test_patterns():
    # 1. Login
    print("Logging in...")
    resp = requests.post(f"{BASE_URL}/user/login", json={'username': 'demo_night', 'password': 'password'})
    if resp.status_code != 200:
        print(f"Login Failed: {resp.text}")
        return
    
    token = resp.json()['access_token']
    print("Got Token.")
    
    # 2. Get Patterns
    print("Requesting Patterns...")
    headers = {'Authorization': f'Bearer {token}'}
    resp = requests.get(f"{BASE_URL}/patterns/analysis", headers=headers)
    
    print(f"Status Code: {resp.status_code}")
    print("Response JSON:")
    try:
        print(resp.json())
    except:
        print(resp.text)

if __name__ == "__main__":
    test_patterns()
