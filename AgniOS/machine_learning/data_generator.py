import pandas as pd
import numpy as np
import random

def generate_synthetic_data(num_samples=2000):
    """
    Generates synthetic data for digestion scoring based on Indian food context.
    """
    
    # Define realistic Indian food items with assigned complexity (1-10)
    # Higher complexity = harder to digest
    food_catalog = {
        'Khichdi': 2,
        'Curd Rice': 2,
        'Idli': 3,
        'Dal Chawal': 3,
        'Roti Sabzi': 4,
        'Dosa': 5,
        'Pulao': 5,
        'Paneer Butter Masala': 8,
        'Biryani': 9,
        'Chole Bhature': 10,
        'Pizza': 9,  # Common urban food
        'Burger': 9,
        'Salad': 2,
        'Fruit Bowl': 1
    }
    
    food_list = list(food_catalog.keys())
    
    meal_timings = ['Breakfast', 'Lunch', 'Dinner', 'Late Night']
    hunger_timings = ['Early', 'Normal', 'Late']
    
    data = []
    
    for _ in range(num_samples):
        # Random inputs
        food_item = random.choice(food_list)
        food_complexity = food_catalog[food_item]
        
        meal_timing = random.choices(meal_timings, weights=[0.3, 0.35, 0.3, 0.05])[0]
        
        # Last meal gap (hours). Normal is 4-6. Late night might be closer to dinner.
        last_meal_gap = round(random.uniform(1.0, 14.0), 1)
        
        # Symptoms
        # Correlation: Complex food + Late night -> Higher likelihood of symptoms
        symptom_prob_modifier = 0
        if food_complexity > 7:
            symptom_prob_modifier += 0.3
        if meal_timing == 'Late Night':
            symptom_prob_modifier += 0.2
        if last_meal_gap < 3.0:
            symptom_prob_modifier += 0.1
            
        heaviness = random.choices(range(1, 11), 
                                  weights=[max(0.1, 1-symptom_prob_modifier) if i < 5 else max(0.1, symptom_prob_modifier) for i in range(1, 11)])[0]
        
        gas = 1 if random.random() < (0.1 + symptom_prob_modifier * 0.5) else 0
        bloating = 1 if random.random() < (0.1 + symptom_prob_modifier * 0.5) else 0
        
        hunger_timing = random.choices(hunger_timings, weights=[0.2, 0.6, 0.2])[0]
        bowel_regularity = 1 if random.random() > (0.1 + symptom_prob_modifier * 0.4) else 0 # 1=Regular, 0=Irregular

        # Logic for "Ground Truth" Digestion Score (0-100)
        # Base Score
        score = 100
        
        # Deductions
        score -= (heaviness * 3) # Max -30
        if gas: score -= 10
        if bloating: score -= 10
        if bowel_regularity == 0: score -= 15
        
        # Timing penalties
        if meal_timing == 'Late Night': score -= 15
        elif meal_timing == 'Dinner' and heaviness > 7: score -= 10
        
        # Gap penalties
        if last_meal_gap < 2.5: score -= 10 # Eating too soon
        if last_meal_gap > 10.0: score -= 5 # Starving (mild penalty)
        
        # Complexity penalty
        score -= (food_complexity * 1.5)
        
        # Hunger timing penalty
        if hunger_timing == 'Late': score -= 5 # Slow digestion
        
        # Add noise
        noise = random.randint(-5, 5)
        score += noise
        
        # Clip
        score = max(0, min(100, score))
        
        # Determination
        if score >= 80:
            classification = 'Strong'
        elif score >= 50:
            classification = 'Moderate'
        else:
            classification = 'Weak'
            
        data.append({
            'food_item': food_item,
            'food_complexity': food_complexity,
            'meal_timing': meal_timing,
            'last_meal_gap_hours': last_meal_gap,
            'heaviness_1_10': heaviness,
            'gas': gas,
            'bloating': bloating,
            'hunger_timing': hunger_timing,
            'bowel_regularity_regular': bowel_regularity,
            'digestion_score': int(score),
            'classification': classification
        })
        
    return pd.DataFrame(data)

if __name__ == "__main__":
    df = generate_synthetic_data()
    print(df.head())
    print("-" * 20)
    print(df['classification'].value_counts())
    df.to_csv('data/synthetic_digestion_data.csv', index=False)
    print("Data saved to data/synthetic_digestion_data.csv")
