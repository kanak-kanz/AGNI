import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import app
from agnios.extensions import db
from agnios.models.user import User
from agnios.models.meal import Meal, Symptom, Score
from agnios.services.scoring import calculate_score
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random
import json

def seed():
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        print("Database cleared and recreated.")

        # --- Users ---
        users_data = [
            {'username': 'demo_iron', 'password': 'password', 'profile': 'Strong'},
            {'username': 'demo_night', 'password': 'password', 'profile': 'LateEater'},
            {'username': 'demo_sensitive', 'password': 'password', 'profile': 'Sensitive'}
        ]
        
        users = {}
        for u in users_data:
            user = User(username=u['username'], password_hash=generate_password_hash(u['password']))
            db.session.add(user)
            db.session.commit()
            users[u['profile']] = user.id
            print(f"Created User: {u['username']} (ID: {user.id})")

        # --- Generate History ---
        # 30 Days
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=30)
        
        for day in range(31):
            curr_date = start_date + timedelta(days=day)
            
            # For each user, log 3 meals
            for profile, user_id in users.items():
                for meal_type in ['Breakfast', 'Lunch', 'Dinner']:
                    
                    # Logic for Profile
                    items = []
                    timing = meal_type
                    symptoms = {'heaviness': 3, 'gas': False, 'bloating': False, 'hunger_timing': 'Normal', 'bowel_regularity': 'Regular'}
                    
                    if profile == 'Strong':
                        if meal_type == 'Breakfast': items = ['Fruits', 'Oats']
                        if meal_type == 'Lunch': items = ['Roti', 'Sabzi', 'Dal']
                        if meal_type == 'Dinner': items = ['Rice', 'Chicken', 'Salad']
                        
                    elif profile == 'LateEater':
                        if meal_type == 'Breakfast': items = ['Tea', 'Toast']
                        if meal_type == 'Lunch': items = ['Rice', 'Dal']
                        if meal_type == 'Dinner': 
                            items = ['Pizza', 'Coke']
                            timing = 'Late Night' # The bad habit
                            symptoms['heaviness'] = 8
                            symptoms['bloating'] = True
                            
                    elif profile == 'Sensitive':
                        if meal_type == 'Breakfast': items = ['Idli'] # Good
                        if meal_type == 'Lunch': items = ['Curd Rice'] # Good
                        if meal_type == 'Dinner': 
                            items = ['Paneer Butter Masala', 'Naan'] # Heavy
                            symptoms['gas'] = True
                            symptoms['heaviness'] = 7
                    
                    # Log Meal
                    meal_time = curr_date.replace(hour=8 if meal_type=='Breakfast' else 13 if meal_type=='Lunch' else 20)
                    if timing == 'Late Night': meal_time = meal_time.replace(hour=23)
                    
                    m = Meal(
                        user_id=user_id,
                        meal_timing=timing,
                        food_items=json.dumps(items),
                        time_since_last_meal=random.uniform(3, 6),
                        timestamp=meal_time
                    )
                    db.session.add(m)
                    db.session.commit()
                    
                    s = Symptom(
                        meal_id=m.id,
                        heaviness=symptoms['heaviness'],
                        gas=symptoms['gas'],
                        bloating=symptoms['bloating'],
                        hunger_timing=symptoms['hunger_timing'],
                        bowel_regularity=symptoms['bowel_regularity']
                    )
                    db.session.add(s)
                    
                    # Calc Score
                    data_dict = {
                        'food_complexity': 5, # Simplified
                        'meal_timing': timing,
                        'last_meal_gap_hours': m.time_since_last_meal,
                        'heaviness': s.heaviness,
                        'gas': s.gas,
                        'bloating': s.bloating,
                        'hunger_timing': s.hunger_timing,
                        'bowel_regularity': s.bowel_regularity
                    }
                    score_val, cls = calculate_score(data_dict, user_id)
                    
                    sc = Score(meal_id=m.id, digestion_score=score_val, classification=cls)
                    db.session.add(sc)
                    db.session.commit()
                    
        print("Seeding Complete!")

if __name__ == '__main__':
    seed()
