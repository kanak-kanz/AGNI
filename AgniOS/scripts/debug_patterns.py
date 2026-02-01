import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import app, db
from agnios.models.user import User
from agnios.models.meal import Meal, Score
from agnios.services.scoring import get_user_history_df
from agnios.services.pattern import detect_problem_foods, analyze_timing_patterns

def debug_all_users():
    with open('debug_output.txt', 'w') as f:
        sys.stdout = f
        try:
            with app.app_context():
                users = User.query.all()
                for user in users:
                    print(f"\n=== User: {user.username} (ID: {user.id}) ===")
                    df = get_user_history_df(user.id)
                    print(f"Total Meals: {len(df)}")
                    if df.empty: continue
                    
                    # Check empty food items
                    empty_foods = df[df['food_items'].apply(len) == 0]
                    print(f"Meals with NO FOOD: {len(empty_foods)}")
                    
                    if len(empty_foods) > 0:
                        print("WARNING: User has meals with empty food list!")
                        
                    # Run detection
                    try:
                        problems = detect_problem_foods(df, threshold_score=80)
                        print(f"Problem Foods Found: {len(problems)}")
                    except Exception as e:
                        print(f"Detection Error: {e}")

        except Exception as e:
             print(f"Top Error: {e}")

if __name__ == "__main__":
    debug_all_users()
