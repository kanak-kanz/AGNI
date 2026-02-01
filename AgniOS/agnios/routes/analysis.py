from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
import json
from agnios.services.scoring import get_user_history_df
from agnios.services.pattern import detect_problem_foods, analyze_timing_patterns, suggest_combinations_to_avoid
from agnios.services.recommendations import RecommendationEngine
from agnios.models.meal import Meal
from machine_learning.training_pipeline import train_user_model

analysis_bp = Blueprint('analysis', __name__)

@analysis_bp.route('/patterns/analysis', methods=['GET'])
@jwt_required()
def get_patterns():
    user_id = get_jwt_identity()
    df = get_user_history_df(user_id)
    
    if df.empty:
        return jsonify({'message': 'No data logged.'}), 400
        
    problem_foods = detect_problem_foods(df)
    timing_stats = analyze_timing_patterns(df)
    combos = suggest_combinations_to_avoid(df)
    
    # Handle NaNs which break JSON
    problem_foods = problem_foods.fillna(0)
    timing_stats = timing_stats.fillna(0)
    combos = combos.fillna(0)

    # formatting output
    return jsonify({
        'problem_foods': problem_foods.to_dict(orient='records') if not problem_foods.empty else [],
        'timing_stats': timing_stats.to_dict(orient='index') if not timing_stats.empty else {},
        'risky_combinations': combos.to_dict(orient='records') if not combos.empty else []
    }), 200

@analysis_bp.route('/recommendations', methods=['GET'])
@jwt_required()
def get_recommendations():
    user_id = get_jwt_identity()
    df = get_user_history_df(user_id)
    
    if df.empty:
        return jsonify({'message': 'No data for recommendations.'}), 400
        
    engine = RecommendationEngine()
    recs = engine.generate_recommendations(df)
    
    return jsonify(recs), 200

@analysis_bp.route('/history/weekly', methods=['GET'])
@jwt_required()
def get_weekly_history():
    user_id = get_jwt_identity()
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    
    meals = Meal.query.filter(
        Meal.user_id==user_id,
        Meal.timestamp >= seven_days_ago
    ).order_by(Meal.timestamp).all()
    
    history = []
    for m in meals:
        if m.score:
            history.append({
                'date': m.timestamp.isoformat(),
                'score': m.score.digestion_score,
                'timing': m.meal_timing
            })
            
    return jsonify(history), 200

@analysis_bp.route('/history/full', methods=['GET'])
@jwt_required()
def get_full_history():
    user_id = get_jwt_identity()
    # Limit to last 50 for performance
    meals = Meal.query.filter_by(user_id=user_id).order_by(Meal.timestamp.desc()).limit(50).all()
    
    history = []
    for m in meals:
        if m.score:
            history.append({
                'id': m.id,
                'date': m.timestamp.isoformat(),
                'food_items': json.loads(m.food_items),
                'meal_timing': m.meal_timing,
                'score': m.score.digestion_score,
                'classification': m.score.classification
            })
            
    return jsonify(history), 200

@analysis_bp.route('/admin/retrain', methods=['POST'])
@jwt_required()
def trigger_retraining():
    user_id = get_jwt_identity()
    # Check admin privileges or allow user to retrain their own
    model = train_user_model(user_id)
    if model:
        return jsonify({'message': 'Model retrained successfully'}), 200
    else:
        return jsonify({'message': 'Not enough data to retrain'}), 400
