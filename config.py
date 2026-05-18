"""Application configuration."""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
  SECRET_KEY = os.environ.get("SECRET_KEY", "smart-medicine-reminder-secret-key-2026")
  SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "database", "medicine.db")
  SQLALCHEMY_TRACK_MODIFICATIONS = False
  ML_MODEL_PATH = os.path.join(BASE_DIR, "ml", "adherence_model.pkl")
  ML_DATASET_PATH = os.path.join(BASE_DIR, "ml", "adherence_dataset.csv")
