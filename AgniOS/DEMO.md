# AGNI OS - Demo Guide

This guide helps you run the full AGNI OS demo with Docker and pre-seeded data.

## Prerequisites
- Docker & Docker Compose installed.

## 1. Quick Start (Docker)
Run the entire stack with one command:
```bash
docker-compose up --build
```
- **Frontend**: [http://localhost:3000](http://localhost:3000)
- **Backend**: [http://localhost:5000](http://localhost:5000)

## 2. Demo Scenarios

We have pre-seeded 3 users for you to explore:

### User A: "Iron Stomach" (Healthy)
- **Username**: `demo_iron`
- **Password**: `password`
- **Likely Score**: > 80 (Green)
- **Patterns**: No significant problems. Good digestion.

### User B: "Night Owl" (Poor Habits)
- **Username**: `demo_night`
- **Password**: `password`
- **Likely Score**: < 50 (Red)
- **Patterns**:
    - **Problem Food**: Pizza, Coke.
    - **Timing**: "Late Night" meals show huge dip in scores.
    - **Recommendation**: "Shift Last Meal earlier".

### User C: "Sensitive" (Specific Intolerance)
- **Username**: `demo_sensitive`
- **Password**: `password`
- **Patterns**:
    - **Problem Food**: Paneer Butter Masala (Heavy/Dairy).
    - **Timing**: Normal, but specific foods cause Gas/Bloating.

## 3. Demo Script
1. **Login** as `demo_night` / `password`.
2. **View Dashboard**: Note the Low Score (Red gauge).
3. **Check Insights**:
   - Scroll to "Pattern Insights".
   - See the "Weekly Trend" graph showing ups and downs.
   - Note "Pizza" in Problem Foods.
4. **Log a "Good" Meal**:
   - Go to "Quick Meal Log".
   - Select `Rice`, `Dal`, `Salad`.
   - Set Heaviness to `2` (Light).
   - Click **Log Meal**.
5. **Observe Update**:
   - The Score Gauge updates immediately.
   - The "Latest Insights" card might change.

## 4. Retraining the ML Model
To simulate the system learning from this new data:
1. Open a terminal.
2. Run:
   ```bash
   curl -X POST http://localhost:5000/api/admin/retrain -H "Authorization: Bearer <YOUR_JWT_HERE>"
   ```
   *(Note: You need to grab the JWT from the Login response or LocalStorage for this advanced step).*
