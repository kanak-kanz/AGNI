# AGNI OS - Digestion Scoring System

This project implements a Digestion Scoring Model using a hybrid Rule-based + ML approach.

## Structure
- `data_generator.py`: Generates synthetic training data.
- `model_training.py`: Trains the Random Forest model and saves it to `models/digestion_model.pkl`.
- `app.py`: Flask API for real-time scoring.
- `requirements.txt`: Dependencies.

## Setup & Running

**Prerequisites:**
Ensure you have Python installed (Anaconda is detected on your system).

1. **Install Dependencies** (if not already):
   ```bash
   C:\Users\hp\anaconda3\python.exe -m pip install -r requirements.txt
   ```

2. **Generate Data & Train Model**:
   ```bash
   C:\Users\hp\anaconda3\python.exe data_generator.py
   C:\Users\hp\anaconda3\python.exe model_training.py
   ```

3. **Run the API**:
   ```bash
   C:\Users\hp\anaconda3\python.exe app.py
   ```
   The API will start at `http://127.0.0.1:5000`.

## API Usage
**Endpoint**: `POST /predict`

**Example Request**:
```json
{
    "food_items": ["Biryani", "Raita"],
    "meal_timing": "Dinner",
    "time_since_last_meal_hours": 5,
    "symptoms": {
        "heaviness": 8,
        "gas": true,
        "bloating": true,
        "hunger_timing": "Late",
        "bowel_regularity": "Irregular"
    }
}
```
