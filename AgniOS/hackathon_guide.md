# AgniOS - The Handbook 📘

> **"We track calories, macros, and steps, but we ignore the most fundamental biological process: Digestion."**

**AgniOS** is an intelligent **Bio-Rhythmic Digestion Tracker**. Unlike generic fitness apps that treat every human the same, AgniOS uses a **Hybrid AI Engine** to learn how *your* specific body reacts to different foods at different times of the day. It combines **Ancient Ayurvedic Wisdom** (Circadian Rhythms) with **Modern Machine Learning** to predict your digestive health and provide real-time 'Antidotes' to fix your gut health.

---

## 1. System Architecture 🏗️

AgniOS follows a modern, decoupled architecture designed for scalability and real-time interaction.

### High-Level Components
1.  **Client Layer (Frontend)**: A responsive Single Page Application (SPA) built with React and Vite. It handles user interaction, data visualization, and API communication.
2.  **API Layer (Backend)**: A Flask-based REST API that serves as the bridge between the client and the refined logic/data layers.
3.  **Intelligence Layer (ML Engine)**: The core brain containing the Scoring, Recommendation, and Pattern Analysis modules.
4.  **Data Layer**: SQLite database using SQLAlchemy ORM for structured data storage.

### Technology Stack
| Component | Technology | Key Libraries |
| :--- | :--- | :--- |
| **Frontend** | React (Vite) | `react-router-dom`, `lucide-react`, `TailwindCSS` |
| **Backend** | Python (Flask) | `flask-cors`, `sqlalchemy` |
| **ML Engine** | Scikit-Learn | `RandomForestRegressor`, `NearestNeighbors`, `Pandas`, `NumPy` |
| **Database** | SQLite | `SQLAlchemy` |

---

## 2. Core Logic & Intelligence 🧠

The "Magic" of AgniOS lies in its three core intelligence modules.

### A. Hybrid Scoring Engine (`scoring.py`)
This module determines the "Digestion Score" (0-100) for a logs meal. It solves the "Cold Start Problem" by using a fallback mechanism:

1.  **Personalized ML Model**:
    *   **Logic**: If the user has sufficient history, a `RandomForestRegressor` personalized to their data is loaded (`user_{id}.pkl`).
    *   **Features**: `food_complexity`, `meal_timing`, `last_meal_gap`, `symptoms` (gas, bloating, etc.).
2.  **Global ML Model**:
    *   **Logic**: If no personal model exists, a pre-trained global model (`digestion_model.pkl`) is used, trained on synthetic data representing general human digestion patterns.
3.  **Rule-Based Fallback**:
    *   **Logic**: If ML prediction fails or input data is anomalous, strict Ayurvedic rules are applied (e.g., Late Night + Heavy Food = -40 points).

### B. Recommendation Engine (`recommendations.py`)
AgniOS doesn't just score; it suggests fixes.

1.  **Collaborative Filtering (K-Nearest Neighbors)**:
    *   The system creates a "User Feature Vector": `[Avg_Score, Heavy_Food_Freq, Late_Night_Freq, Milk_Intolerance_Flag]`.
    *   It finds the nearest "successful" users in the vector space and suggests *their* successful strategies (e.g., "Eat dinner by 7 PM").
2.  **Ayurvedic "Antidotes"**:
    *   The system maps specific food items to natural remedies.
    *   **Example**: "You ate **Dal**? Chew **Ginger & Hing** to reduce gas."
    *   **Example**: "You ate **Pizza**? Drink **warm water** to aid digestion."

### C. Pattern Recognition (`pattern.py`)
This module analyzes historical data to find hidden trends.
*   **Problem Foods**: Identifies specific items that consistently average a score < 80.
*   **Timing Analysis**: correlates meal times (Breakfast vs. Late Night) with digestion scores.
*   **Risky Combinations**: Uses association analysis to find pairs that drop scores (e.g., "Milk + Fish").

---

## 3. Frontend & UX Design 🎨

The interface is built with a **Glassmorphism** design system to feel premium, modern, and "alive".

### Key Design Elements
*   **Visuals**: Translucent glass panels (`backdrop-blur`), vibrant background gradients (Orange/Purple), and floating UI elements.
*   **Responsiveness**: Fully responsive layout tailored for mobile usage (common for food logging).

### Component Breakdown
*   **`DigestionDashboard`**: The home view displaying the current metabolic fire (Agni) status and daily summary.
*   **`QuickMealLogger`**: A streamlined form for rapid data entry (What did you eat? When? How do you feel?).
*   **`PatternInsights`**: Visualizes the output of the Pattern Recognition module (Problem Foods, Timing graphs).

---

## 4. Developer Guide 💻

### Prerequisites
*   **Python 3.8+**
*   **Node.js 16+**

### Backend Setup
1.  Navigate to the project root.
2.  Install python dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Generate initial training data and models:
    ```bash
    python -m machine_learning.data_generator
    python -m machine_learning.model_training
    ```
4.  Start the Flask Server:
    ```bash
    python app.py
    ```
    *Server runs on `http://localhost:5000`*

### Frontend Setup
1.  Navigate to the frontend directory:
    ```bash
    cd frontend
    ```
2.  Install packages:
    ```bash
    npm install
    ```
3.  Start the Development Server:
    ```bash
    npm run dev
    ```
    *App runs on `http://localhost:5173`*

---

## 5. Troubleshooting 🔧

*   **Error: "Data not found"**:
    *   *Fix*: Run `python -m machine_learning.data_generator` to create `data/synthetic_digestion_data.csv`.
*   **Error: "Failed to load global model"**:
    *   *Fix*: Run `python -m machine_learning.model_training` to create `ml_artifacts/digestion_model.pkl`.
*   **Frontend Check**:
    *   Ensure the backend is running on port 5000. The frontend proxies requests or points directly to localhost:5000.

---

## 6. Future Roadmap 🚀

-   **Wearable Sync**: Oura/Apple Watch integration for HRV correlation.
-   **Computer Vision**: Photo-based food logging using OpenAI Vision.
-   **Microbiome Data**: Integration with gut-biome test results for clinical precision.
