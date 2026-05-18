"""Load trained model and predict patient adherence."""
import os
import pickle

from config import Config

FEATURE_COLUMNS = ["age", "missed_count", "medicines_per_day", "adherence_history"]


def load_model():
  """Load Random Forest model from .pkl file."""
  if not os.path.exists(Config.ML_MODEL_PATH):
    from ml.train_model import train_and_save_model
    train_and_save_model()

  with open(Config.ML_MODEL_PATH, "rb") as f:
    return pickle.load(f)


def compute_risk_level(adherence_history, missed_count, prediction, adherent_probability):
  """
  Classify patient adherence risk as Low, Medium, or High.
  Combines ML prediction with rule-based clinical thresholds.
  """
  if prediction == 1 and adherence_history >= 80 and missed_count <= 3:
    level = "Low"
    description = "Excellent adherence pattern. Continue your current medication routine."
    badge_class = "success"
  elif prediction == 0 or adherence_history < 45 or missed_count > 12:
    level = "High"
    description = "High risk of medication non-adherence. Consult your doctor and set stricter reminders."
    badge_class = "danger"
  else:
    level = "Medium"
    description = "Moderate adherence risk. Improve consistency by marking doses on the dashboard."
    badge_class = "warning"

  return {
    "level": level,
    "description": description,
    "badge_class": badge_class,
    "score": round(adherent_probability if prediction == 1 else 100 - adherent_probability, 1),
  }


def predict_adherence(age, missed_count, medicines_per_day, adherence_history):
  """
  Predict whether patient is adherent or non-adherent.
  Returns dict with label, probability, risk level, and feature values.
  """
  model = load_model()
  features = [[age, missed_count, medicines_per_day, adherence_history]]
  prediction = int(model.predict(features)[0])
  probabilities = model.predict_proba(features)[0]
  adherent_probability = round(float(probabilities[1]) * 100, 2)

  risk = compute_risk_level(
    adherence_history, missed_count, prediction, adherent_probability
  )

  return {
    "prediction": prediction,
    "label": "Adherent" if prediction == 1 else "Non-Adherent",
    "confidence": round(float(max(probabilities)) * 100, 2),
    "adherent_probability": adherent_probability,
    "risk": risk,
    "features": {
      "age": age,
      "missed_count": missed_count,
      "medicines_per_day": medicines_per_day,
      "adherence_history": adherence_history,
    },
  }
