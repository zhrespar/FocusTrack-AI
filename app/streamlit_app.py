import streamlit as st
import pandas as pd
import numpy as np
import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"

classification_model = joblib.load(MODEL_DIR / "final_classification_model.pkl")
classification_scaler = joblib.load(MODEL_DIR / "final_classification_scaler.pkl")
feature_columns = joblib.load(MODEL_DIR / "final_feature_columns.pkl")

regression_model = joblib.load(MODEL_DIR / "best_robust_regression_model.pkl")
regression_scaler = joblib.load(MODEL_DIR / "robust_regression_scaler.pkl")

processed_data = pd.read_csv(
    DATA_DIR / "processed_behavioral_productivity_dataset_30min_dated.csv"
)

class_target_candidates = [
    "productivity_class_encoded",
    "productivity_class",
    "target_class",
    "class"
]

score_target_candidates = [
    "productivity_score",
    "productivity_score_encoded",
    "score",
    "target_score"
]

class_target_col = next(
    (col for col in class_target_candidates if col in processed_data.columns),
    None
)

score_target_col = next(
    (col for col in score_target_candidates if col in processed_data.columns),
    None
)

available_feature_columns = [
    col for col in feature_columns
    if col in processed_data.columns
]

base_features_df = processed_data[available_feature_columns]

default_feature_values = base_features_df.median(
    numeric_only=True
).to_dict()


def feature_range(feature_name, fallback_min=0.0, fallback_max=1.0):
    if feature_name in processed_data.columns:
        values = processed_data[feature_name].dropna()

        if len(values) > 0:
            q05 = float(values.quantile(0.05))
            q95 = float(values.quantile(0.95))
            median = float(values.median())

            if q05 == q95:
                q05 = float(values.min())
                q95 = float(values.max())

            if q05 == q95:
                q05 = fallback_min
                q95 = fallback_max

            return q05, q95, median

    return fallback_min, fallback_max, (fallback_min + fallback_max) / 2


def get_real_sample_for_class(class_id):
    if class_target_col is not None:
        subset = processed_data[processed_data[class_target_col] == class_id]

        if len(subset) > 0:
            return subset.sample(1, random_state=42).iloc[0].to_dict()

    return default_feature_values.copy()


def safe_value(source_dict, feature_name, fallback):
    value = source_dict.get(feature_name, fallback)

    try:
        return float(value)
    except Exception:
        return float(fallback)


def normalize_regression_score(raw_score):
    """
    Regression çıktısını eğitim datasındaki gerçek productivity_score dağılımına göre
    0-100 aralığına normalize eder.
    Direkt 100'e clip yapmaz.
    """

    raw_score = float(raw_score)

    if score_target_col is not None:
        train_scores = processed_data[score_target_col].dropna()

        if len(train_scores) > 0:
            target_min = float(train_scores.quantile(0.01))
            target_max = float(train_scores.quantile(0.99))

            if target_max > target_min:
                normalized_score = (
                    (raw_score - target_min) /
                    (target_max - target_min)
                ) * 100
            else:
                normalized_score = raw_score
        else:
            normalized_score = raw_score
    else:
        normalized_score = raw_score

    if normalized_score <= 1.5:
        normalized_score *= 100

    normalized_score = float(np.clip(normalized_score, 0, 99))

    return normalized_score


class_labels = {
    0: "Fake Productive",
    1: "Distracted",
    2: "Productive",
    3: "Deep Focus"
}

scenario_to_class = {
    "Custom": None,
    "Fake Productive": 0,
    "Distracted": 1,
    "Productive": 2,
    "Deep Focus": 3
}

st.set_page_config(
    page_title="FocusTrack AI",
    page_icon="🎯",
    layout="wide"
)

st.markdown("""
<style>
header {display: none !important;}
[data-testid="stToolbar"] {display: none !important;}
[data-testid="stDecoration"] {display: none !important;}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

.stApp {
    background:
        radial-gradient(circle at top left, rgba(0, 180, 255, 0.22), transparent 28%),
        radial-gradient(circle at top right, rgba(168, 85, 247, 0.20), transparent 30%),
        linear-gradient(135deg, #020617 0%, #07111f 45%, #0f172a 100%);
    color: #e5e7eb;
}

.block-container {
    max-width: 1180px;
    padding-top: 1.2rem;
    padding-bottom: 2rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(15,23,42,0.98), rgba(2,6,23,0.98));
    border-right: 1px solid rgba(148,163,184,0.22);
}

[data-testid="stSidebar"] * {
    color: #f8fafc;
}

.hero {
    position: relative;
    overflow: hidden;
    min-height: 185px;
    padding: 34px 38px;
    border-radius: 24px;
    background:
        radial-gradient(circle at 82% 45%, rgba(56,189,248,0.28), transparent 18%),
        radial-gradient(circle at 72% 30%, rgba(168,85,247,0.24), transparent 20%),
        linear-gradient(135deg, rgba(15,23,42,0.94), rgba(15,23,42,0.62));
    border: 1px solid rgba(148,163,184,0.30);
    box-shadow: 0 18px 50px rgba(0,0,0,0.42);
    margin-bottom: 22px;
}

.hero::after {
    content: "🧠";
    position: absolute;
    right: 55px;
    top: 28px;
    font-size: 88px;
    opacity: 0.24;
    filter: drop-shadow(0 0 18px rgba(56,189,248,0.75));
}

.hero-title {
    font-size: 50px;
    line-height: 1.05;
    font-weight: 900;
    letter-spacing: -1.5px;
    color: #f8fafc;
    margin-bottom: 10px;
}

.hero-title span {
    background: linear-gradient(90deg, #38bdf8, #8b5cf6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-subtitle {
    color: #cbd5e1;
    font-size: 19px;
    margin-bottom: 18px;
}

.badge {
    display: inline-block;
    padding: 8px 14px;
    margin-right: 8px;
    margin-top: 6px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 800;
    background: rgba(15,23,42,0.55);
}

.badge-blue { color: #38bdf8; border: 1px solid rgba(56,189,248,0.45); }
.badge-purple { color: #c084fc; border: 1px solid rgba(192,132,252,0.45); }
.badge-green { color: #4ade80; border: 1px solid rgba(74,222,128,0.45); }
.badge-yellow { color: #facc15; border: 1px solid rgba(250,204,21,0.45); }

.glass-card {
    padding: 20px;
    border-radius: 20px;
    background: linear-gradient(135deg, rgba(15,23,42,0.82), rgba(30,41,59,0.52));
    border: 1px solid rgba(148,163,184,0.26);
    box-shadow: 0 12px 35px rgba(0,0,0,0.30);
    min-height: 132px;
}

.card-title {
    font-size: 19px;
    font-weight: 900;
    color: #f8fafc;
    margin-bottom: 8px;
}

.card-text {
    font-size: 14px;
    color: #cbd5e1;
    line-height: 1.6;
}

.section-panel {
    padding: 20px 22px;
    border-radius: 20px;
    background: rgba(15,23,42,0.72);
    border: 1px solid rgba(148,163,184,0.24);
    box-shadow: 0 12px 35px rgba(0,0,0,0.24);
    margin-top: 20px;
}

.section-title {
    color: #f8fafc;
    font-size: 24px;
    font-weight: 900;
    margin-bottom: 14px;
}

.stButton > button {
    width: 100%;
    border-radius: 14px;
    border: 1px solid rgba(56,189,248,0.55);
    background: linear-gradient(90deg, rgba(14,165,233,0.38), rgba(147,51,234,0.42));
    color: white;
    font-weight: 900;
    padding: 0.75rem 1rem;
}

.result-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin-top: 18px;
}

.result-card {
    padding: 22px;
    border-radius: 20px;
    background: linear-gradient(135deg, rgba(6,78,59,0.82), rgba(15,23,42,0.75));
    border: 1px solid rgba(74,222,128,0.35);
    box-shadow: 0 12px 30px rgba(16,185,129,0.18);
}

.result-label {
    color: #d1fae5;
    font-size: 14px;
    margin-bottom: 8px;
}

.result-value {
    color: #4ade80;
    font-size: 34px;
    font-weight: 950;
}

.score-value {
    color: #f8fafc;
    font-size: 34px;
    font-weight: 950;
}

.score-value span {
    color: #4ade80;
}

.interpretation {
    padding: 16px 18px;
    border-radius: 16px;
    background: rgba(250,204,21,0.08);
    border: 1px solid rgba(250,204,21,0.35);
    color: #fde68a;
    margin-top: 16px;
}

.footer {
    text-align: center;
    color: #94a3b8;
    margin-top: 30px;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <div class="hero-title">🎯 Focus<span>Track AI</span></div>
    <div class="hero-subtitle">
        Behavioral Productivity Classification and Score Prediction System
    </div>
    <span class="badge badge-blue">Saved Model Demo</span>
    <span class="badge badge-purple">Classification</span>
    <span class="badge badge-green">Regression</span>
    <span class="badge badge-yellow">Streamlit GUI</span>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("## ⚙️ Session Inputs")
st.sidebar.caption("Gerçek dataset aralıklarına göre hazırlanmış demo inputları.")

task_type = st.sidebar.selectbox(
    "Current Task Type",
    ["Research", "Studying", "Coding", "Writing", "General Work"]
)

preset = st.sidebar.selectbox(
    "Demo Scenario",
    ["Custom", "Fake Productive", "Distracted", "Productive", "Deep Focus"]
)

scenario_class = scenario_to_class[preset]

if scenario_class is not None:
    base_input_values = get_real_sample_for_class(scenario_class)
else:
    base_input_values = default_feature_values.copy()

ts_min, ts_max, ts_med = feature_range("typing_speed", 0.0, 100.0)
ms_min, ms_max, ms_med = feature_range("mouse_speed", 0.0, 100.0)
si_min, si_max, si_med = feature_range("scroll_intensity", 0.0, 100.0)
ir_min, ir_max, ir_med = feature_range("idle_ratio", 0.0, 1.0)
pa_min, pa_max, pa_med = feature_range("productive_app_ratio", 0.0, 1.0)
npa_min, npa_max, npa_med = feature_range("nonproductive_app_ratio", 0.0, 1.0)
cs_min, cs_max, cs_med = feature_range("context_switch_rate", 0.0, 20.0)
if_min, if_max, if_med = feature_range("interaction_frequency", 0.0, 100.0)
tb_min, tb_max, tb_med = feature_range("tab_switch_count", 0.0, 50.0)

typing_speed = st.sidebar.slider(
    "Typing Speed", ts_min, ts_max, safe_value(base_input_values, "typing_speed", ts_med)
)

mouse_speed = st.sidebar.slider(
    "Mouse Speed", ms_min, ms_max, safe_value(base_input_values, "mouse_speed", ms_med)
)

scroll_intensity = st.sidebar.slider(
    "Scroll Intensity", si_min, si_max, safe_value(base_input_values, "scroll_intensity", si_med)
)

idle_ratio = st.sidebar.slider(
    "Idle Ratio",
    max(0.0, ir_min),
    min(1.0, ir_max),
    min(1.0, max(0.0, safe_value(base_input_values, "idle_ratio", ir_med)))
)

productive_app_ratio = st.sidebar.slider(
    "Productive App Ratio",
    max(0.0, pa_min),
    min(1.0, pa_max),
    min(1.0, max(0.0, safe_value(base_input_values, "productive_app_ratio", pa_med)))
)

nonproductive_app_ratio = st.sidebar.slider(
    "Non-Productive App Ratio",
    max(0.0, npa_min),
    min(1.0, npa_max),
    min(1.0, max(0.0, safe_value(base_input_values, "nonproductive_app_ratio", npa_med)))
)

context_switch_rate = st.sidebar.slider(
    "Context Switch Rate", cs_min, cs_max, safe_value(base_input_values, "context_switch_rate", cs_med)
)

interaction_frequency = st.sidebar.slider(
    "Interaction Frequency", if_min, if_max, safe_value(base_input_values, "interaction_frequency", if_med)
)

tab_switch_count = st.sidebar.slider(
    "Tab Switch Count", tb_min, tb_max, safe_value(base_input_values, "tab_switch_count", tb_med)
)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="glass-card">
        <div class="card-title">📊 Behavioral Inputs</div>
        <div class="card-text">
        Input ranges are generated from the real dataset distribution.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="glass-card">
        <div class="card-title">🧠 Classification Output</div>
        <div class="card-text">
        The saved classification model predicts the productivity class.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="glass-card">
        <div class="card-title">📈 Regression Output</div>
        <div class="card-text">
        The saved regression model predicts productivity score, then it is normalized using training score distribution.
        </div>
    </div>
    """, unsafe_allow_html=True)

display_input_df = pd.DataFrame([{
    "Task Type": task_type,
    "Demo Scenario": preset,
    "Typing Speed": round(typing_speed, 3),
    "Mouse Speed": round(mouse_speed, 3),
    "Scroll Intensity": round(scroll_intensity, 3),
    "Idle Ratio": round(idle_ratio, 3),
    "Productive App Ratio": round(productive_app_ratio, 3),
    "Non-Productive App Ratio": round(nonproductive_app_ratio, 3),
    "Context Switch Rate": round(context_switch_rate, 3),
    "Interaction Frequency": round(interaction_frequency, 3),
    "Tab Switch Count": round(tab_switch_count, 3),
}])

st.markdown('<div class="section-panel"><div class="section-title">Input Preview</div>', unsafe_allow_html=True)
st.dataframe(display_input_df, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

input_values = base_input_values.copy()

for feature in feature_columns:
    if feature not in input_values:
        input_values[feature] = default_feature_values.get(feature, 0)

manual_inputs = {
    "typing_speed": typing_speed,
    "mouse_speed": mouse_speed,
    "scroll_intensity": scroll_intensity,
    "idle_ratio": idle_ratio,
    "productive_app_ratio": productive_app_ratio,
    "nonproductive_app_ratio": nonproductive_app_ratio,
    "context_switch_rate": context_switch_rate,
    "interaction_frequency": interaction_frequency,
    "tab_switch_count": tab_switch_count,
}

for key, value in manual_inputs.items():
    if key in input_values:
        input_values[key] = value

category_map = {
    "Research": "app_category_Browser",
    "Studying": "app_category_Learning",
    "Coding": "app_category_Coding",
    "Writing": "app_category_Productivity",
    "General Work": "app_category_Productivity",
}

app_category_columns = [
    col for col in feature_columns
    if "app_category" in col.lower()
]

for col in app_category_columns:
    input_values[col] = 0

selected_category_col = category_map.get(task_type)

if selected_category_col in input_values:
    input_values[selected_category_col] = 1

task_type_columns = [
    col for col in feature_columns
    if "task_type" in col.lower()
]

for col in task_type_columns:
    input_values[col] = 0

for col in task_type_columns:
    if task_type.lower().replace(" ", "_") in col.lower().replace(" ", "_"):
        input_values[col] = 1
        break

input_df = pd.DataFrame([input_values])
input_df = input_df[feature_columns]

st.markdown('<div class="section-panel"><div class="section-title">Prediction Panel</div>', unsafe_allow_html=True)

if st.button("✦ Predict Productivity", use_container_width=True):

    classification_scaled = classification_scaler.transform(input_df)
    regression_scaled = regression_scaler.transform(input_df)

    predicted_class = int(classification_model.predict(classification_scaled)[0])
    raw_score = float(regression_model.predict(regression_scaled)[0])

    predicted_score = normalize_regression_score(raw_score)

    predicted_label = class_labels.get(predicted_class, predicted_class)

    st.markdown(f"""
    <div class="result-grid">
        <div class="result-card">
            <div class="result-label">Predicted Productivity Class</div>
            <div class="result-value">{predicted_label}</div>
        </div>
        <div class="result-card">
            <div class="result-label">Predicted Productivity Score</div>
            <div class="score-value">{predicted_score:.2f} <span>/ 100</span></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if hasattr(classification_model, "predict_proba"):
        probabilities = classification_model.predict_proba(classification_scaled)[0]

        prob_df = pd.DataFrame({
            "Class": [class_labels.get(i, i) for i in range(len(probabilities))],
            "Probability": [round(float(p), 4) for p in probabilities],
        })

        st.markdown("### Classification Probabilities")
        st.bar_chart(prob_df.set_index("Class"))

    if predicted_class == 3:
        interpretation = "The model predicts a deep focus session based on learned behavioral signals."
    elif predicted_class == 2:
        interpretation = "The model predicts a productive work pattern with balanced activity signals."
    elif predicted_class == 1:
        interpretation = "The model predicts a distracted session. Switching or idle behavior may affect this result."
    else:
        interpretation = "The model predicts a fake or low-quality productivity pattern."

    st.markdown(f"""
    <div class="interpretation">
        <b>System Interpretation</b><br>
        {interpretation}
    </div>
    """, unsafe_allow_html=True)

    with st.expander("Technical model input check"):
        st.write("Model input shape:", input_df.shape)
        st.write("Number of model features:", len(feature_columns))
        st.write("Raw regression output:", raw_score)
        st.write("Normalized productivity score:", predicted_score)
        st.write("Class target column:", class_target_col)
        st.write("Score target column:", score_target_col)
        st.dataframe(input_df, use_container_width=True)

st.markdown('</div>', unsafe_allow_html=True)

st.markdown("""
<div class="footer">
🛡️ FocusTrack AI | Saved Classification + Regression Model Demo
</div>
""", unsafe_allow_html=True)