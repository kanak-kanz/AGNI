import requests
import json
import time

BASE_URL = 'http://127.0.0.1:5000/api'

def test_api():
    # 1. Register
    username = f"testuser_{int(time.time())}"
    password = "password123"
    
    print(f"Registering {username}...")
    resp = requests.post(f"{BASE_URL}/user/register", json={
        "username": username,
        "password": password
    })
    print(f"Register: {resp.status_code} - {resp.json()}")
    if resp.status_code != 201: return
    
    # 2. Login
    print("Logging in...")
    resp = requests.post(f"{BASE_URL}/user/login", json={
        "username": username,
        "password": password
    })
    print(f"Login: {resp.status_code}")
    if resp.status_code != 200: return
    
    token = resp.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    
    # 3. Log Meals (Log 5 meals to trigger logic)
    print("Logging Meals...")
    
    for i in range(25):
        payload = {
            "food_items": ["Biryani" if i % 2 == 0 else "Curd Rice"],
            "meal_timing": "Late Night" if i % 2 == 0 else "Lunch",
            "time_since_last_meal_hours": 3,
            "symptoms": {
                "heaviness": 8 if i % 2 == 0 else 2,
                "gas": True if i % 2 == 0 else False,
                "bloating": False,
                "hunger_timing": "Normal",
                "bowel_regularity": "Regular"
            }
        }
        resp = requests.post(f"{BASE_URL}/meal/log", json=payload, headers=headers)
        print(f"Log Meal {i+1}: Score={resp.json().get('digestion_score')}")
        
    # 4. Get Current Score
    resp = requests.get(f"{BASE_URL}/digestion/score", headers=headers)
    print(f"Current Score: {resp.json()}")
    
    # 5. Get Recommendations
    resp = requests.get(f"{BASE_URL}/recommendations", headers=headers)
    print("\nRecommendations:")
    print(json.dumps(resp.json(), indent=2))
    
    # 6. Weekly History
    resp = requests.get(f"{BASE_URL}/history/weekly", headers=headers)
    print(f"\nWeekly History Count: {len(resp.json())}")

if __name__ == "__main__":
    try:
        test_api()
    except Exception as e:
        print(f"Test Failed: Is the server running? {e}")
