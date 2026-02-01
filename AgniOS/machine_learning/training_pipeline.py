import sqlite3
import pandas as pd
import numpy as np
import json
import pickle
import os
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error
from agnios.utils.common import get_food_complexity

DB_PATH = 'data/agni_os.db'
MODELS_DIR = 'ml_artifacts'

def fetch_user_data(user_id):
    conn = sqlite3.connect(DB_PATH)
    query = """
    SELECT 
        m.id, m.meal_timing, m.food_items, m.time_since_last_meal,
        s.heaviness, s.gas, s.bloating, s.hunger_timing, s.bowel_regularity,
        sc.digestion_score
    FROM meal m
    JOIN symptom s ON m.id = s.meal_id
    JOIN score sc ON m.id = sc.meal_id
    WHERE m.user_id = ?
    ORDER BY m.timestamp ASC
    """
    df = pd.read_sql_query(query, conn, params=(user_id,))
    conn.close()
    return df

def feature_engineering(df):
    if df.empty: return pd.DataFrame()
    
    # Process Food Complexity
    df['food_items_list'] = df['food_items'].apply(json.loads)
    df['food_complexity'] = df['food_items_list'].apply(get_food_complexity)
    
    # Rename columns to match model expectations
    # Expected: food_complexity, meal_timing, last_meal_gap_hours, heaviness_1_10, gas, bloating, hunger_timing, bowel_regularity_regular
    
    df['last_meal_gap_hours'] = df['time_since_last_meal']
    df['heaviness_1_10'] = df['heaviness']
    df['gas'] = df['gas'].astype(int)
    df['bloating'] = df['bloating'].astype(int)
    df['bowel_regularity_regular'] = df['bowel_regularity'].apply(lambda x: 1 if x == 'Regular' else 0)
    
    # Categorical Encoding
    # In a real pipeline, we should use the SAME encoder as training. 
    # For now, we will assume OneHotEncoding or similar. 
    # Since Random Forest can handle raw numericals, we need to encode strings.
    # To keep it simple and consistent with the initial model_training.py:
    # We need to replicate the Pipeline steps or use the same OneHot logic.
    # Currently `model_training.py` uses a Pipeline with OneHotEncoder.
    
    # We will select columns required for X
    features = [
        'food_complexity', 'meal_timing', 'last_meal_gap_hours', 
        'heaviness_1_10', 'gas', 'bloating', 'hunger_timing', 'bowel_regularity_regular'
    ]
    
    return df[features], df['digestion_score']

def train_user_model(user_id):
    print(f"Starting pipeline for User {user_id}...")
    
    # 1. Data Collection
    raw_df = fetch_user_data(user_id)
    print(f"Fetched {len(raw_df)} records.")
    
    if len(raw_df) < 20:
        print("Not enough data (<20). Skipping training.")
        return None
        
    # 2. Feature Extaction
    X, y = feature_engineering(raw_df)
    
    # 3. Model Training
    # We need to handle categorical variables 'meal_timing' and 'hunger_timing'
    # We'll use the same structure as model_training.py but encapsulated here
    from sklearn.compose import ColumnTransformer
    from sklearn.preprocessing import OneHotEncoder
    from sklearn.pipeline import Pipeline
    
    categorical_features = ['meal_timing', 'hunger_timing']
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ],
        remainder='passthrough'
    )
    
    model = Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(n_estimators=100, random_state=42))
    ])
    
    # Cross Validation
    scores = cross_val_score(model, X, y, cv=3, scoring='neg_mean_absolute_error')
    print(f"CV MAE: {-scores.mean():.2f}")
    
    model.fit(X, y)
    
    # 4. Save Model
    if not os.path.exists(MODELS_DIR):
        os.makedirs(MODELS_DIR)
        
    model_path = os.path.join(MODELS_DIR, f'user_{user_id}.pkl')
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
        
    print(f"Model saved to {model_path}")
    return model

if __name__ == "__main__":
    # Test run for specific user
    # In a real scenario, this iterates over all active users
    # For demo, we check user 1
    train_user_model(3)
