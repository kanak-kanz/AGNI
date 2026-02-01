import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
from collections import Counter
import random

class RecommendationEngine:
    def __init__(self):
        # Mock "Knowledge Base" of other users
        # Features: [Avg_Score, Heavy_Food_Freq, Late_Night_Freq, Milk_Intolerance_Flag]
        # Success Strategies: What helped them improve
        self.user_database = pd.DataFrame([
            {'user_id': 1, 'features': [45, 0.8, 0.9, 0], 'success': 'Eat dinner by 7 PM'},
            {'user_id': 2, 'features': [55, 0.4, 0.2, 1], 'success': 'Avoid dairy at night'},
            {'user_id': 3, 'features': [40, 0.9, 0.1, 0], 'success': 'Walk 1000 steps after meals'},
            {'user_id': 4, 'features': [85, 0.1, 0.0, 0], 'success': 'Maintain current routine'},
            {'user_id': 5, 'features': [50, 0.6, 0.8, 1], 'success': 'Warm water with meals'},
            {'user_id': 6, 'features': [48, 0.7, 0.7, 0], 'success': 'Eat dinner by 7 PM'}, # Reinforcing pattern
        ])
        
        self.model = NearestNeighbors(n_neighbors=2, metric='euclidean')
        # Check if database is populated before fitting
        if not self.user_database.empty:
             # Stack features into a 2D array
            X_train = np.stack(self.user_database['features'].values)
            self.model.fit(X_train)

    def extract_user_features(self, history_df):
        """
        Converts user history into the feature vector format.
        [Avg_Score, Heavy_Food_Freq, Late_Night_Freq, Milk_Intolerance_Flag]
        """
        avg_score = history_df['digestion_score'].mean()
        
        # Heavy food freq (Complexity > 7) - Need complexity mapping or simple check
        # Assuming we can inspect food items or use data_generator map usually
        # Here we do a simple keyword check for demo
        heavy_keywords = ['Biryani', 'Pizza', 'Burger', 'Paneer']
        
        # Helper to count heavy foods
        def is_heavy(items_list):
            return any(k in items_list for k in heavy_keywords)
            
        heavy_count = history_df['food_items'].apply(is_heavy).sum()
        heavy_freq = heavy_count / len(history_df)
        
        late_night_freq = (history_df['meal_timing'] == 'Late Night').mean()
        
        # Detect if Milk causes drops
        # Compare avg score with milk vs without
        # Handle list of items
        has_milk = history_df['food_items'].apply(lambda x: 'Milk' in x)
        if has_milk.sum() > 0:
            milk_score = history_df[has_milk]['digestion_score'].mean()
            no_milk_score = history_df[~has_milk]['digestion_score'].mean()
            milk_intolerance = 1 if (no_milk_score - milk_score) > 15 else 0
        else:
            milk_intolerance = 0
            
        return np.array([avg_score, heavy_freq, late_night_freq, milk_intolerance])

    def get_rule_based_recommendations(self, history_df, user_features):
        """
        Generates logic-based suggestions.
        """
        recs = {}
        
        # Unpack features [Avg_Score, Heavy_Food_Freq, Late_Night_Freq, Milk_Intolerance_Flag]
        avg_score, heavy_freq, late_freq, milk_flag = user_features
        
        # 1. Timing
        if late_freq > 0.2:
            recs['timing_suggestion'] = "Shift your last meal to before 8 PM. Late meals are correlating with lower scores."
        else:
            recs['timing_suggestion'] = "Your meal timing is good. Keep a consistent schedule."

        # 2. Preparation / Food Choice
        if heavy_freq > 0.4:
            recs['preparation_tip'] = "Your diet is high in heavy/complex foods. Try steaming or boiling instead of frying for 3 days."
        else:
            recs['preparation_tip'] = "Include more warm, cooked meals to aid digestion."
            
        # 3. Combination
        if milk_flag:
            recs['combination_fix'] = "We detected a sensitivity to Dairy. Avoid combining Milk with Fruits or Salts."
        else:
            # Check for other patterns
            # Simple heuristic
            recs['combination_fix'] = "Chew your food 32 times. No specific bad combos detected yet."
            
        return recs

    def get_collaborative_recommendation(self, user_features):
        """
        Finds what worked for similar users.
        """
        distances, indices = self.model.kneighbors([user_features])
        
        # Get neighbors
        neighbor_indices = indices[0]
        neighbor_dist = distances[0]
        
        strategies = []
        for i, idx in enumerate(neighbor_indices):
            # Only consider if they are somewhat close
            if neighbor_dist[i] < 50: # Arbitrary distance threshold
                strategies.append(self.user_database.iloc[idx]['success'])
                
        if strategies:
            # Return most common strategy
            common = Counter(strategies).most_common(1)[0][0]
            return common, 0.85 # Mock confidence
        else:
            return "Audit your water intake.", 0.50

    def generate_recommendations(self, history_df):
        user_features = self.extract_user_features(history_df)
        recs = {}
        
        # --- 1. Timing Optimization (Circadian Rhythms) ---
        # Logic: Late Night meals are the biggest disruptor.
        late_freq = user_features[2] # [Avg, Heavy, Late, Milk]
        if late_freq > 0.3:
            recs['timing'] = {
                'status': 'Attention Needed',
                'msg': f"You eat late {int(late_freq*100)}% of the time. Circadian digestion peaks at noon. Shift dinner to before 8 PM.",
                'icon': 'Clock'
            }
        elif late_freq > 0.1:
            recs['timing'] = {
                'status': 'Moderate',
                'msg': "Your timing is generally good, but try to be consistent with your dinner window.",
                'icon': 'Clock'
            }
        else:
            recs['timing'] = {
                'status': 'Optimal',
                'msg': "Excellent circadian alignment. Your meal timing supports optimal metabolic fire (Agni).",
                'icon': 'Check'
            }

        # --- 2. Food Preparation (Ayurvedic Antidotes) ---
        # Logic: Find worst performing food and suggest a fix.
        # We'll do a quick analysis here similar to pattern.py but lighter
        exploded = history_df.explode('food_items')
        problem_foods = exploded.groupby('food_items')['digestion_score'].mean().sort_values()
        
        # Knowledge Base of Antidotes
        antidotes = {
            'Dal': 'Add Ginger & Hing (Asafoetida) to reduce gas.',
            'Rice': 'Add a Clove or Cardamom while cooking.',
            'Curd': 'Avoid at night. Add roasted Cumin + Black Pepper.',
            'Milk': 'Drink warm with a pinch of Turmeric or Nutmeg.',
            'Salad': 'Steam lightly or add Olive Oil + Black Pepper.',
            'Roti': 'Ensure it is well-cooked. Add Ajwain to dough.',
            'Pizza': 'Drink warm water with it. Avoid cold drinks.',
            'Burger': 'Eat only during lunch (peak fire). Chew thoroughly.',
            'Bread': 'Toast well. consume with warm soup.'
        }
        
        worst_food = None
        prep_msg = "Your food choices are balancing well."
        
        for food, score in problem_foods.items():
            if score < 70 and food in antidotes:
                worst_food = food
                prep_msg = f"Low scores detected with {food}. Fix: {antidotes[food]}"
                break
        
        if not worst_food and not problem_foods.empty:
             # If no specific antidote found but scores are low
             worst_generic = problem_foods.index[0]
             if problem_foods.iloc[0] < 60:
                 prep_msg = f"{worst_generic} seems strictly hard for you. Try finding a lighter alternative."

        recs['preparation'] = {
            'status': 'Actionable' if worst_food else 'Stable',
            'msg': prep_msg,
            'icon': 'Flame'
        }

        # --- 3. Portion Awareness (Heaviness Logic) ---
        # Logic: Check correlation between reported 'Heaviness' and 'Score'
        # history_df comes from get_user_history_df which HAS 'heaviness_1_10'
        if 'heaviness_1_10' in history_df.columns:
            heavy_meals = history_df[history_df['heaviness_1_10'] >= 7]
            if not heavy_meals.empty:
                avg_score_heavy = heavy_meals['digestion_score'].mean()
                avg_score_normal = history_df[history_df['heaviness_1_10'] < 7]['digestion_score'].mean()
                
                # Check directly if heaviness crashes the score
                if avg_score_heavy < 60:
                     drop = int(avg_score_normal - avg_score_heavy)
                     recs['portion'] = {
                         'status': 'Warning',
                         'msg': f"High fullness (7+/10) drops your score by ~{drop} pts. Stop eating at 75% capacity.",
                         'icon': 'Scale'
                     }
                else:
                    recs['portion'] = {
                        'status': 'Good',
                        'msg': "Your digestion handles heavy meals reasonably well.",
                        'icon': 'Scale'
                    }
            else:
                 recs['portion'] = {
                    'status': 'Unknown',
                    'msg': "Log your 'Heaviness' levels to get portion insights.",
                    'icon': 'Scale'
                }
        else:
             recs['portion'] = {
                'status': 'Error',
                'msg': "Heaviness data missing.",
                'icon': 'Alert'
            }

        return recs

# --- Testing ---
if __name__ == "__main__":
    from agnios.services.pattern import generate_user_history
    
    print("Generating synthetic history for validation...")
    # Simulate a user with late dinners and heavy food
    history = generate_user_history(days=45)
    
    # Inject heavy data for testing logic
    # (The generator already does some, but let's ensure we hit the thresholds)
    
    engine = RecommendationEngine()
    recommendations = engine.generate_recommendations(history)
    
    import json
    print("\n--- Recommendations Output ---")
    print(json.dumps(recommendations, indent=2))
