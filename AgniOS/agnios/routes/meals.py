from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import json
from datetime import datetime
from agnios.extensions import db
from agnios.models.meal import Meal, Symptom, Score
from agnios.services.scoring import calculate_score
from agnios.utils.common import get_food_complexity 

meals_bp = Blueprint('meals', __name__)

@meals_bp.route('/meal/log', methods=['POST'])
@jwt_required()
def log_meal():
    user_id = get_jwt_identity()
    data = request.json
    
    # 1. Create Meal
    food_items = data.get('food_items', [])
    meal = Meal(
        user_id=user_id,
        meal_timing=data.get('meal_timing', 'Lunch'),
        food_items=json.dumps(food_items),
        time_since_last_meal=data.get('time_since_last_meal_hours', 4.0),
        timestamp=datetime.utcnow() 
    )
    db.session.add(meal)
    db.session.commit() # Commit to get ID
    
    # 2. Create Symptom
    symptoms = data.get('symptoms', {})
    symptom = Symptom(
        meal_id=meal.id,
        heaviness=symptoms.get('heaviness', 0),
        gas=symptoms.get('gas', False),
        bloating=symptoms.get('bloating', False),
        hunger_timing=symptoms.get('hunger_timing', 'Normal'),
        bowel_regularity=symptoms.get('bowel_regularity', 'Regular')
    )
    db.session.add(symptom)
    
    # 3. Calculate Score using Hybrid Logic
    calc_data = {
        'food_complexity': get_food_complexity(food_items),
        'meal_timing': meal.meal_timing,
        'last_meal_gap_hours': meal.time_since_last_meal,
        'heaviness': symptom.heaviness,
        'gas': symptom.gas,
        'bloating': symptom.bloating,
        'hunger_timing': symptom.hunger_timing,
        'bowel_regularity': symptom.bowel_regularity
    }
    
    score_val, classification = calculate_score(calc_data, user_id)
    
    score = Score(
        meal_id=meal.id,
        digestion_score=score_val,
        classification=classification
    )
    db.session.add(score)
    db.session.commit()
    
    return jsonify({
        'message': 'Meal logged',
        'digestion_score': score_val,
        'classification': classification
    }), 201

@meals_bp.route('/digestion/score', methods=['GET'])
@jwt_required()
def get_current_score():
    user_id = get_jwt_identity()
    # Get last meal score
    last_meal = Meal.query.filter_by(user_id=user_id).order_by(Meal.timestamp.desc()).first()
    if last_meal and last_meal.score:
        return jsonify({
            'score': last_meal.score.digestion_score,
            'classification': last_meal.score.classification,
            'timestamp': last_meal.timestamp
        }), 200
    return jsonify({'message': 'No data'}), 404
