import pandas as pd
import numpy as np
from collections import defaultdict
from itertools import combinations
from datetime import datetime, timedelta
import random

# --- Analysis Functions ---

def detect_problem_foods(history_df, threshold_score=50):
    """
    Identifies foods that consistently result in low digestion scores.
    """
    # Flatten if food_items is a list in the dataframe
    # Assuming history_df has 'food_items' column which is a list of strings
    
    # Explode the list of foods to separate rows
    exploded_df = history_df.explode('food_items')
    
    # Group by food item
    stats = exploded_df.groupby('food_items').agg(
        avg_score=('digestion_score', 'mean'),
        count=('digestion_score', 'count'),
        failure_rate=('digestion_score', lambda x: (x < threshold_score).mean())
    ).reset_index()
    
    # Filter for significant data (at least 1 occurrence) AND low score (< 80)
    # 80 is the cutoff for "Strong" digestion. Anything below is worth noting.
    problem_foods = stats[(stats['count'] >= 1) & (stats['avg_score'] < 80)].sort_values('avg_score', ascending=True)
    
    return problem_foods

def analyze_timing_patterns(history_df):
    """
    Analyzes digestion performance based on meal timing.
    """
    timing_stats = history_df.groupby('meal_timing').agg(
        avg_score=('digestion_score', 'mean'),
        count=('digestion_score', 'count'),
        std_dev=('digestion_score', 'std')
    ).sort_values('avg_score')
    
    return timing_stats

def suggest_combinations_to_avoid(history_df, min_support=2):
    """
    Identifies pairs of foods that often lead to poor digestion using simple association analysis.
    """
    bad_meals = history_df[history_df['digestion_score'] < 50]
    
    pair_counts = defaultdict(int)
    pair_scores = defaultdict(list)
    
    for _, row in history_df.iterrows():
        foods = row['food_items']
        score = row['digestion_score']
        if len(foods) < 2:
            continue
            
        # Sort to ensure consistent pairs
        for combo in combinations(sorted(foods), 2):
            pair_counts[combo] += 1
            pair_scores[combo].append(score)
            
    results = []
    for pair, scores in pair_scores.items():
        if len(scores) >= min_support:
            avg_score = np.mean(scores)
            if avg_score < 60: # Threshold for "bad" combination
                results.append({
                    'combination': f"{pair[0]} + {pair[1]}",
                    'avg_score': round(avg_score, 1),
                    'occurrences': len(scores)
                })
    
    if not results:
        return pd.DataFrame(columns=['combination', 'avg_score', 'occurrences'])
        
    return pd.DataFrame(results).sort_values('avg_score')

def analyze_trends(history_df, window=7):
    """
    Performs time-series analysis to show trends.
    """
    # Ensure date column is datetime
    if 'date' not in history_df.columns:
        return None
        
    df = history_df.sort_values('date')
    df['rolling_avg'] = df['digestion_score'].rolling(window=window, min_periods=1).mean()
    
    return df[['date', 'digestion_score', 'rolling_avg']]

# --- Test Data Generation ---

def generate_user_history(days=30):
    """
    Generates a realistic 30-day meal history for a single user.
    Includes built-in patterns:
    1. Dairy + Citrus = Bad
    2. Late Night = Bad
    """
    start_date = datetime.now() - timedelta(days=days)
    data = []
    
    foods = ['Rice', 'Dal', 'Roti', 'Sabzi', 'Curd', 'Orange', 'Milk', 'Spicy Curry', 'Salad', 'Pizza']
    
    for day in range(days):
        current_date = start_date + timedelta(days=day)
        
        # 3 Meals a day
        for meal_type in ['Breakfast', 'Lunch', 'Dinner']:
            
            # Determine Meal Items
            if meal_type == 'Breakfast':
                items = random.sample(['Milk', 'Orange', 'Toast', 'Oats'], k=2)
            elif meal_type == 'Lunch':
                items = random.sample(['Rice', 'Dal', 'Curd', 'Sabzi', 'Salad'], k=random.randint(2,3))
            else:
                items = random.sample(['Roti', 'Spicy Curry', 'Pizza', 'Salad'], k=random.randint(1,3))
                
            # Random timing variations
            hour = 8 if meal_type == 'Breakfast' else 13 if meal_type == 'Lunch' else 21
            meal_time = current_date.replace(hour=hour, minute=random.randint(0, 59))
            
            # Timing Label
            timing_label = meal_type
            if meal_type == 'Dinner' and random.random() < 0.2:
                timing_label = 'Late Night' # 20% chance of late dinner
                
            # Calculate Synthetic Score Logic
            score = 85 # Base healthy
            
            # Pattern 1: Dairy + Citrus (Milk + Orange)
            if 'Milk' in items and 'Orange' in items:
                score -= 40
                
            # Pattern 2: Late Night
            if timing_label == 'Late Night':
                score -= 20
                if 'Pizza' in items or 'Spicy Curry' in items:
                    score -= 20 # Double penalty
            
            # Pattern 3: Milk for some (Lactose intolerance simulation)
            if 'Milk' in items: 
                score -= random.randint(0, 10)

            # Random noise
            score += random.randint(-10, 10)
            score = max(0, min(100, score))
            
            # Classification
            classification = 'Strong' if score >= 80 else 'Moderate' if score >= 50 else 'Weak'
            
            data.append({
                'date': meal_time,
                'food_items': items,
                'meal_timing': timing_label,
                'digestion_score': score,
                'classification': classification
            })
            
    return pd.DataFrame(data)

# --- Main Execution ---

if __name__ == "__main__":
    print("Generating User History...")
    history = generate_user_history(days=45)
    print(f"Generated {len(history)} meal records.")
    
    print("\n--- 1. Problem Foods ( Avg Score < 60 ) ---")
    problems = detect_problem_foods(history)
    print(problems[problems['avg_score'] < 75].to_string())
    
    print("\n--- 2. Timing Patterns ---")
    timing = analyze_timing_patterns(history)
    print(timing)
    
    print("\n--- 3. Risky Combinations ---")
    combos = suggest_combinations_to_avoid(history)
    print(combos)
    
    print("\n--- 4. Trend Analysis (Last 5 records) ---")
    trends = analyze_trends(history)
    print(trends.tail())
