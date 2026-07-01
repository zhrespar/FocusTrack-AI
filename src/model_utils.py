import joblib

def load_classification_model():
    return joblib.load("models/tuned_logistic_regression.pkl")

def load_regression_model():
    return joblib.load("models/linear_regression.pkl")