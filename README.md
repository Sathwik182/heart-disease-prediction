# Heart Disease Prediction - Modern Dark UI (Flask)

## What's included
- Flask backend (`app.py`)
- Modern dark themed frontend (`templates/` + `static/style.css`)
- `requirements.txt`
- `model/` folder (empty) — put your trained `heart_model.pkl` here

## How to run
1. Create a Python virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate   # on Linux / macOS
   venv\Scripts\activate    # on Windows PowerShell
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Put your trained scikit-learn model as `model/heart_model.pkl`.
   The model should expect input features in this order:
   `['age','sex','cp','trestbps','chol','fbs','restecg','thalach','exang','oldpeak','slope','ca','thal']`
4. Run the app:
   ```bash
   python app.py
   ```
5. Open `http://127.0.0.1:5000` in your browser.

## Notes
- We do not include a pre-trained model for licensing/privacy reasons. If you need, I can provide training code separately.
- The UI is responsive and dark-themed, built with simple CSS (no external frameworks required).
