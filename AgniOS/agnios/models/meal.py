from datetime import datetime
import json
from agnios.extensions import db

class Meal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    meal_timing = db.Column(db.String(50), nullable=False) # Breakfast, Lunch, etc.
    food_items = db.Column(db.String(500), nullable=False) # JSON stored as string
    time_since_last_meal = db.Column(db.Float, nullable=True)
    
    # Relationships
    symptom = db.relationship('Symptom', backref='meal', uselist=False)
    score = db.relationship('Score', backref='meal', uselist=False)

class Symptom(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    meal_id = db.Column(db.Integer, db.ForeignKey('meal.id'), nullable=False)
    heaviness = db.Column(db.Integer, default=0)
    gas = db.Column(db.Boolean, default=False)
    bloating = db.Column(db.Boolean, default=False)
    hunger_timing = db.Column(db.String(50), default='Normal')
    bowel_regularity = db.Column(db.String(50), default='Regular')

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    meal_id = db.Column(db.Integer, db.ForeignKey('meal.id'), nullable=False)
    digestion_score = db.Column(db.Integer, nullable=False)
    classification = db.Column(db.String(50), nullable=False)
