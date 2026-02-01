import pandas as pd
import pickle
import os
import json
from agnios.models import Meal
from agnios.utils.common import rule_based_scoring

def load_model_for_user(user_id):
    """
    Attempts to load a personalized model for the user.
    Falls back to global model, then to None.
    """
    
    # 1. Try User Model
    # Assuming execution from root directory
    user_model_path = f'ml_artifacts/user_{user_id}.pkl'
    if os.path.exists(user_model_path):
        try:
            with open(user_model_path, 'rb') as f:
                return pickle.load(f), "Personalized"
        except Exception as e:
            print(f"Failed to load user model: {e}")
            
    # 2. Try Global Model
    global_model_path = 'ml_artifacts/digestion_model.pkl'
    if os.path.exists(global_model_path):
        try:
            with open(global_model_path, 'rb') as f:
                return pickle.load(f), "Global"
        except Exception as e:
            print(f"Failed to load global model: {e}")
            
    return None, "None"
    # ... (rest of commented out code or just cutoff)

def calculate_score(data_dict, user_id=None):
    model, model_type = load_model_for_user(user_id)
    
    if model:
        # ML Prediction
        input_df = pd.DataFrame([{
            'food_complexity': data_dict['food_complexity'],
            'meal_timing': data_dict['meal_timing'],
            'last_meal_gap_hours': data_dict['last_meal_gap_hours'], 
            'heaviness_1_10': data_dict['heaviness'],
            'gas': int(data_dict['gas']),
            'bloating': int(data_dict['bloating']),
            'hunger_timing': data_dict['hunger_timing'],
            'bowel_regularity_regular': 1 if data_dict['bowel_regularity'] == 'Regular' else 0
        }])
        
        try:
            score = model.predict(input_df)[0]
            # print(f"Using {model_type} Model for User {user_id}")
        except Exception as e:
            print(f"Prediction Error with {model_type} model: {e}")
            score = rule_based_scoring(data_dict) # Fallback if model features mismatch
    else:
        # Rule Based Fallback
        score = rule_based_scoring(data_dict)
        # print("Using Rule-Based Scoring")

    score = int(max(0, min(100, score)))
    
    if score >= 80: cls = 'Strong'
    elif score >= 50: cls = 'Moderate'
    else: cls = 'Weak'
    
    print(f"[Scoring] User: {user_id}, Model: {model_type}, Inputs: {data_dict}, Score: {score}")
    return score, cls

def get_user_history_df(user_id):
    # Join Meal, Symptom, Score
    meals = Meal.query.filter_by(user_id=user_id).all()
    data = []
    for m in meals:
        if m.score and m.symptom:
            data.append({
                'date': m.timestamp,
                'food_items': json.loads(m.food_items),
                'meal_timing': m.meal_timing,
                'digestion_score': m.score.digestion_score,
                'classification': m.score.classification,
                'heaviness_1_10': m.symptom.heaviness,
                'gas': 1 if m.symptom.gas else 0,
                'bloating': 1 if m.symptom.bloating else 0,
                'hunger_timing': m.symptom.hunger_timing,
                'bowel_regularity': m.symptom.bowel_regularity
            })
    return pd.DataFrame(data)
