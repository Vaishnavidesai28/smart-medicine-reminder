"""Train Random Forest model and save as .pkl file."""
import os
import pickle
import sys

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# Allow running as: python ml/train_model.py
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ml.generate_dataset import generate_sample_dataset, DATASET_PATH

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "ml", "adherence_model.pkl")

FEATURE_COLUMNS = ["age", "missed_count", "medicines_per_day", "adherence_history"]


def train_and_save_model():
  """Train Random Forest classifier and persist model to disk."""
  if not os.path.exists(DATASET_PATH):
    generate_sample_dataset()

  df = pd.read_csv(DATASET_PATH)
  X = df[FEATURE_COLUMNS]
  y = df["adherent"]

  X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
  )

  model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
  model.fit(X_train, y_train)

  predictions = model.predict(X_test)
  accuracy = accuracy_score(y_test, predictions)
  print(f"Model accuracy: {accuracy:.2%}")
  print(classification_report(y_test, predictions, target_names=["Non-Adherent", "Adherent"]))

  os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
  with open(MODEL_PATH, "wb") as f:
    pickle.dump(model, f)

  print(f"Model saved to {MODEL_PATH}")
  return model


if __name__ == "__main__":
  train_and_save_model()
