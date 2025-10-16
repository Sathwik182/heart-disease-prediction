from flask import Flask, render_template, request, send_from_directory
import numpy as np
import pickle
import os

app = Flask(__name__)

MODEL_PATH = os.path.join(os.path.dirname(
    __file__), 'model', 'heart_model.pkl')

# Helper: load model if exists


def load_model():
    if os.path.exists(MODEL_PATH):
        try:
            with open(MODEL_PATH, 'rb') as f:
                return pickle.load(f)
        except Exception as e:
            print('Failed loading model:', e)
            return None
    return None


model = load_model()


def generate_health_report(patient_data, prediction, probability):
    """Generate comprehensive health report based on patient data"""

    # Basic prediction
    risk_level = "HIGH" if prediction == 1 else "LOW"
    risk_percentage = probability * 100 if probability else 85 if prediction == 1 else 15

    # Analyze individual parameters
    analyses = []

    # Age analysis
    age = patient_data['age']
    if age < 40:
        age_status = "Young"
        age_risk = "Low age-related risk"
    elif age < 60:
        age_status = "Middle-aged"
        age_risk = "Moderate age-related risk"
    else:
        age_status = "Senior"
        age_risk = "Higher age-related risk"

    analyses.append({
        'parameter': 'Age',
        'value': f"{int(age)} years",
        'status': age_status,
        'risk': age_risk,
        'recommendation': 'Regular health checkups recommended' if age >= 40 else 'Maintain healthy lifestyle'
    })

    # Blood Pressure analysis
    bp = patient_data['trestbps']
    if bp < 120:
        bp_status = "Normal"
        bp_risk = "Optimal blood pressure"
    elif bp < 140:
        bp_status = "Elevated"
        bp_risk = "Prehypertension - monitor closely"
    else:
        bp_status = "High"
        bp_risk = "Hypertension - requires attention"

    analyses.append({
        'parameter': 'Resting Blood Pressure',
        'value': f"{int(bp)} mmHg",
        'status': bp_status,
        'risk': bp_risk,
        'recommendation': 'Lifestyle changes and medical consultation' if bp >= 140 else 'Continue monitoring'
    })

    # Cholesterol analysis
    chol = patient_data['chol']
    if chol < 200:
        chol_status = "Desirable"
        chol_risk = "Healthy cholesterol levels"
    elif chol < 240:
        chol_status = "Borderline"
        chol_risk = "Moderately elevated cholesterol"
    else:
        chol_status = "High"
        chol_risk = "High cholesterol - needs management"

    analyses.append({
        'parameter': 'Cholesterol',
        'value': f"{int(chol)} mg/dl",
        'status': chol_status,
        'risk': chol_risk,
        'recommendation': 'Dietary changes and possible medication' if chol >= 240 else 'Continue healthy diet'
    })

    # Heart Rate analysis
    thalach = patient_data['thalach']
    max_hr = 220 - age
    if thalach > max_hr * 0.85:
        hr_status = "Excellent"
        hr_risk = "Strong cardiovascular fitness"
    elif thalach > max_hr * 0.70:
        hr_status = "Good"
        hr_risk = "Good cardiovascular capacity"
    else:
        hr_status = "Below Average"
        hr_risk = "May benefit from cardio exercise"

    analyses.append({
        'parameter': 'Maximum Heart Rate',
        'value': f"{int(thalach)} bpm",
        'status': hr_status,
        'risk': hr_risk,
        'recommendation': 'Regular cardiovascular exercise' if thalach < max_hr * 0.70 else 'Maintain current fitness level'
    })

    # Chest Pain Type analysis
    cp = patient_data['cp']
    cp_types = {0: "Typical angina", 1: "Atypical angina",
                2: "Non-anginal pain", 3: "Asymptomatic"}
    cp_status = cp_types.get(int(cp), "Unknown")
    cp_risk = "No chest pain" if cp == 3 else "Chest pain present - requires evaluation"

    analyses.append({
        'parameter': 'Chest Pain Type',
        'value': cp_status,
        'status': "Normal" if cp == 3 else "Abnormal",
        'risk': cp_risk,
        'recommendation': 'Medical evaluation recommended' if cp != 3 else 'Continue monitoring'
    })

    # Gender analysis
    sex = patient_data['sex']
    gender = "Male" if sex == 1 else "Female"
    gender_risk = "Higher risk profile" if sex == 1 else "Lower risk profile"

    analyses.append({
        'parameter': 'Gender',
        'value': gender,
        'status': gender,
        'risk': gender_risk,
        'recommendation': 'Regular cardiovascular monitoring' if sex == 1 else 'Continue preventive care'
    })

    # Exercise Induced Angina analysis
    exang = patient_data['exang']
    exang_status = "Yes" if exang == 1 else "No"
    exang_risk = "Exercise intolerance present" if exang == 1 else "No exercise-related symptoms"

    analyses.append({
        'parameter': 'Exercise Induced Angina',
        'value': exang_status,
        'status': "Present" if exang == 1 else "Absent",
        'risk': exang_risk,
        'recommendation': 'Immediate medical evaluation' if exang == 1 else 'Continue regular exercise'
    })

    # ST Depression analysis
    oldpeak = patient_data['oldpeak']
    if oldpeak == 0:
        st_status = "Normal"
        st_risk = "No ST depression detected"
    elif oldpeak < 1:
        st_status = "Mild"
        st_risk = "Mild ST depression"
    else:
        st_status = "Significant"
        st_risk = "Significant ST depression - requires attention"

    analyses.append({
        'parameter': 'ST Depression',
        'value': f"{oldpeak} mm",
        'status': st_status,
        'risk': st_risk,
        'recommendation': 'Cardiologist consultation' if oldpeak >= 1 else 'Continue monitoring'
    })

    # Generate overall recommendations
    recommendations = []
    if prediction == 1:  # High risk
        recommendations = [
            "Consult a cardiologist immediately for comprehensive evaluation",
            "Implement lifestyle changes: quit smoking, exercise regularly",
            "Monitor blood pressure and cholesterol levels closely",
            "Consider stress management techniques",
            "Follow a heart-healthy diet (Mediterranean diet recommended)"
        ]
    else:  # Low risk
        recommendations = [
            "Continue maintaining healthy lifestyle habits",
            "Regular annual health checkups",
            "Maintain balanced diet and regular exercise",
            "Monitor family history of heart disease",
            "Stay informed about cardiovascular health"
        ]

    # Generate report summary
    report = {
        'risk_level': risk_level,
        'risk_percentage': risk_percentage,
        'overall_assessment': f"Based on the analysis of your cardiovascular parameters, you are at {risk_level} risk of developing heart disease.",
        'confidence': f"{risk_percentage:.1f}%",
        'analyses': analyses,
        'recommendations': recommendations,
        'next_steps': "Schedule a follow-up consultation with your healthcare provider" if prediction == 1 else "Continue preventive care and regular monitoring"
    }

    return report


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/cardiovascular')
def cardiovascular():
    model_status = 'loaded' if model is not None else 'missing'
    return render_template('cardiovascular.html', model_status=model_status)


@app.route('/iot')
def iot():
    return render_template('iot.html')


@app.route('/predict', methods=['POST'])
def predict():
    if model is None:
        return render_template('result.html', prediction_text='Model file not found. Put your trained model as model/heart_model.pkl', error=True)

    try:
        # Collect essential parameters from form
        patient_data = {
            'age': float(request.form.get('age', 50)),
            'sex': float(request.form.get('sex', 1)),
            'cp': float(request.form.get('cp', 0)),
            'trestbps': float(request.form.get('trestbps', 120)),
            'chol': float(request.form.get('chol', 200)),
            'thalach': float(request.form.get('thalach', 150)),
            'exang': float(request.form.get('exang', 0)),
            'oldpeak': float(request.form.get('oldpeak', 0))
        }

        # Set default values for missing parameters (required by model)
        default_values = {
            'fbs': 0,      # Fasting blood sugar - assume normal
            'restecg': 0,  # Resting ECG - assume normal
            'slope': 1,    # Slope - assume upsloping
            'ca': 0,       # Number of major vessels - assume none
            'thal': 1      # Thalassemia - assume normal
        }

        # Combine patient data with defaults
        for key, value in default_values.items():
            if key not in patient_data:
                patient_data[key] = value

        # Create features array in expected order for the model
        feature_names = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs',
                         'restecg', 'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal']
        features = [patient_data[name] for name in feature_names]

        final = np.array([features])
        pred = model.predict(final)
        proba = None
        if hasattr(model, 'predict_proba'):
            try:
                proba = model.predict_proba(final).max()
            except:
                proba = None

        # Generate detailed health report
        report = generate_health_report(patient_data, int(pred[0]), proba)
        return render_template('cardiovascular_report.html', report=report, patient_data=patient_data)
    except Exception as e:
        return render_template('result.html', prediction_text=f'Error during prediction: {e}', error=True)


@app.route('/iot-predict', methods=['POST'])
def iot_predict():
    try:
        # Collect IoT sensor data
        iot_features = {
            'heart_rate': float(request.form.get('heart_rate', 0)),
            'blood_pressure': float(request.form.get('blood_pressure', 0)),
            'temperature': float(request.form.get('temperature', 0)),
            'oxygen_sat': float(request.form.get('oxygen_sat', 0)),
            'activity': float(request.form.get('activity', 0)),
            'sleep': float(request.form.get('sleep', 0)),
            'stress': float(request.form.get('stress', 0)),
            'weight': float(request.form.get('weight', 0)),
            'steps': float(request.form.get('steps', 0)),
            'device_id': request.form.get('device_id', 'unknown')
        }

        # Simple IoT-based health assessment logic
        risk_score = 0

        # Heart rate assessment (normal: 60-100 BPM)
        if iot_features['heart_rate'] < 60 or iot_features['heart_rate'] > 100:
            risk_score += 2

        # Blood pressure assessment (normal: <140/90)
        if iot_features['blood_pressure'] > 140:
            risk_score += 3

        # Temperature assessment (normal: 36.1-37.2°C)
        if iot_features['temperature'] < 36.1 or iot_features['temperature'] > 37.2:
            risk_score += 1

        # Oxygen saturation (normal: >95%)
        if iot_features['oxygen_sat'] < 95:
            risk_score += 2

        # Activity level (higher is better)
        if iot_features['activity'] < 5:
            risk_score += 1

        # Sleep quality (higher is better)
        if iot_features['sleep'] < 5:
            risk_score += 1

        # Stress level (higher is worse)
        if iot_features['stress'] > 7:
            risk_score += 2

        # Determine risk level
        if risk_score >= 6:
            prediction_text = 'High Health Risk 🚨'
            confidence = min(0.95, 0.6 + (risk_score * 0.05))
        elif risk_score >= 3:
            prediction_text = 'Moderate Health Risk ⚠️'
            confidence = 0.5 + (risk_score * 0.05)
        else:
            prediction_text = 'Low Health Risk ✅'
            confidence = 0.8 - (risk_score * 0.1)

        return render_template('result.html',
                               prediction_text=f"IoT Analysis: {prediction_text}",
                               probability=confidence,
                               error=False,
                               iot_data=iot_features)
    except Exception as e:
        return render_template('result.html',
                               prediction_text=f'Error during IoT prediction: {e}',
                               error=True)


@app.route('/download-example-model')
def download_example():
    # This is a placeholder route in case you want to offer a sample model.
    return "Add your model file at model/heart_model.pkl (we don't include a pre-trained model for privacy/licensing)."


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
