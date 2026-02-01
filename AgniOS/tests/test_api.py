import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import unittest
import json
from app import app

class TestDigestionAPI(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_prediction_strong(self):
        payload = {
            "food_items": ["Fruit Bowl"],
            "meal_timing": "Breakfast",
            "time_since_last_meal_hours": 12,
            "symptoms": {
                "heaviness": 2,
                "gas": False,
                "bloating": False,
                "hunger_timing": "Normal",
                "bowel_regularity": "Regular"
            }
        }
        response = self.app.post('/predict', 
                                 data=json.dumps(payload),
                                 content_type='application/json')
        data = response.get_json()
        print(f"\nTest Strong: {data}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data['classification'], 'Strong')

    def test_prediction_weak(self):
        payload = {
            "food_items": ["Biryani"],
            "meal_timing": "Late Night",
            "time_since_last_meal_hours": 2,
            "symptoms": {
                "heaviness": 9,
                "gas": True,
                "bloating": True,
                "hunger_timing": "Late",
                "bowel_regularity": "Irregular"
            }
        }
        response = self.app.post('/predict', 
                                 data=json.dumps(payload),
                                 content_type='application/json')
        data = response.get_json()
        print(f"\nTest Weak: {data}")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(data['digestion_score'] < 50)
        self.assertEqual(data['classification'], 'Weak')

if __name__ == '__main__':
    unittest.main()
