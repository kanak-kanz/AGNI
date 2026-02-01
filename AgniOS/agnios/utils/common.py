import random

FOOD_COMPLEXITY_MAP = {
    'Khichdi': 2, 'Curd Rice': 2, 'Salad': 2, 'Fruit Bowl': 1,
    'Idli': 3, 'Dal Chawal': 3,
    'Roti Sabzi': 4,
    'Dosa': 5, 'Pulao': 5,
    'Paneer Butter Masala': 8,
    'Biryani': 9, 'Pizza': 9, 'Burger': 9,
    'Chole Bhature': 10
}

def get_food_complexity(food_list):
    if not food_list: return 5
    # Handle both string (JSON loaded) and list inputs if necessary, 
    # but normally this expects a list of strings
    if isinstance(food_list, str):
        # Fallback if somehow just a single string passed
        return FOOD_COMPLEXITY_MAP.get(food_list, 5)
        
    complexities = [FOOD_COMPLEXITY_MAP.get(f, 5) for f in food_list]
    return max(complexities)

def rule_based_scoring(data):
    """
    Calculates digestion score based on Ayurvedic/Medical heuristics.
    Used when not enough data for ML.
    """
    # Extract features
    complexity = data.get('food_complexity', 5)
    meal_timing = data.get('meal_timing', 'Lunch')
    gap = data.get('last_meal_gap_hours', 4)
    heaviness = data.get('heaviness_1_10', data.get('heaviness', 0))
    gas = data.get('gas', 0)
    bloating = data.get('bloating', 0)
    
    # Handle bowel regularity mapping
    bowel_input = data.get('bowel_regularity_regular', data.get('bowel_regularity', 'Regular'))
    # If it's the string 'Regular', score 1, else 0? 
    # Logic in app.py was: 1 if 'Regular' else 0.
    # Here we need to interpret the value.
    if isinstance(bowel_input, str):
        bowel = 1 if bowel_input == 'Regular' else 0
    else:
        bowel = bowel_input
    
    print(f"[RuleScoring] Inputs: {data}")
    print(f"[RuleScoring] Extracted: H={heaviness}, G={gas}, B={bloating}, C={complexity}, Timing={meal_timing}, Gap={gap}")
    
    score = 100
    
    # Symptom Penalties (Immediate Feedback)
    score -= (heaviness * 3)
    if gas: score -= 10
    if bloating: score -= 10
    if bowel == 0: score -= 10 # Irregular
    
    print(f"[RuleScoring] After Symptoms: {score}")

    # Context Penalties
    if meal_timing == 'Late Night': 
        score -= 20
        if complexity > 6: score -= 10 # Double whammy
        
    if gap < 2.5: score -= 10
    
    print(f"[RuleScoring] After Context: {score}")

    # Complexity Baseline
    score -= (complexity * 2)
    
    print(f"[RuleScoring] Final: {int(max(0, min(100, score)))}")
    return int(max(0, min(100, score)))
