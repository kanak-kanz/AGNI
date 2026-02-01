import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, r2_score
import pickle
import os

def train_model():
    # 1. Load Data
    if not os.path.exists('data/synthetic_digestion_data.csv'):
        print("Data not found. Please run data_generator.py first.")
        return

    df = pd.read_csv('data/synthetic_digestion_data.csv')
    
    # 2. Features and Target
    # We drop 'digestion_score' (target) and 'classification' (derived from score)
    # We also drop 'food_item' as we are using 'food_complexity' as a proxy, 
    # but we could include it if we OneHotEncode it. 
    # For simplicity and generalization, let's stick to complexity.
    
    X = df.drop(columns=['digestion_score', 'classification', 'food_item'])
    y = df['digestion_score']
    
    # 3. Preprocessing
    # Categorical features: meal_timing, hunger_timing
    # Numerical/Boolean features: food_complexity, last_meal_gap_hours, heaviness_1_10, gas, bloating, bowel_regularity_regular
    
    categorical_features = ['meal_timing', 'hunger_timing']
    
    # Create a column transformer
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ],
        remainder='passthrough' # Keep numerical columns as is
    )
    
    # 4. Pipeline
    model = Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(n_estimators=100, random_state=42))
    ])
    
    # 5. Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training Model...")
    model.fit(X_train, y_train)
    
    # 6. Evaluate
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Model Training Complete.")
    print(f"MAE: {mae:.2f}")
    print(f"R2 Score: {r2:.2f}")
    
    # 7. Save Model
    if not os.path.exists('ml_artifacts'):
        os.makedirs('ml_artifacts')
        
    with open('ml_artifacts/digestion_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    print("Model saved to ml_artifacts/digestion_model.pkl")

if __name__ == "__main__":
    train_model()
