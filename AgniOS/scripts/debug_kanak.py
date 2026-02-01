import requests
import json
from app import app, create_access_token, User

BASE_URL = 'http://127.0.0.1:5000/api'

def debug_kanak_token(user_id):
    with app.app_context():
        # 1. Generate Token Directly
        # Ensure identity is string as per previous fix
        token = create_access_token(identity=str(user_id))
        print(f"Generated Token for User ID {user_id}")
        
    # 2. Call API
    headers = {'Authorization': f'Bearer {token}'}
    print("Fetching Patterns...")
    resp = requests.get(f"{BASE_URL}/patterns/analysis", headers=headers)
    
    print(f"Status: {resp.status_code}")
    try:
        data = resp.json()
        print(json.dumps(data, indent=2))
        
        # Validation checks
        if 'problem_foods' in data and len(data['problem_foods']) == 0:
            print("ALERT: problem_foods is EMPTY list.")
        elif 'problem_foods' not in data:
            print("ALERT: problem_foods KEY MISSING.")
        else:
            print(f"SUCCESS: Found {len(data['problem_foods'])} problem foods.")
            
    except:
        print("Response not JSON:")
        print(resp.text)

if __name__ == "__main__":
    print("Testing Kanak (ID 4)...")
    debug_kanak_token(4)
    print("\n" + "="*30 + "\n")
    print("Testing Kanak (ID 5)...")
    debug_kanak_token(5)
