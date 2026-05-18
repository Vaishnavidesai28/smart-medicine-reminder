"""SQLAlchemy database models."""
from datetime import datetime, date

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
  """Registered patient/user account."""
  __tablename__ = "users"

  id = db.Column(db.Integer, primary_key=True)
  username = db.Column(db.String(80), unique=True, nullable=False)
  email = db.Column(db.String(120), unique=True, nullable=False)
  password_hash = db.Column(db.String(256), nullable=False)
  age = db.Column(db.Integer, default=30)
  created_at = db.Column(db.DateTime, default=datetime.utcnow)

  medicines = db.relationship("Medicine", backref="user", lazy=True, cascade="all, delete-orphan")
  history = db.relationship("MedicineHistory", backref="user", lazy=True, cascade="all, delete-orphan")

  def set_password(self, password):
    self.password_hash = generate_password_hash(password)

  def check_password(self, password):
    return check_password_hash(self.password_hash, password)


class Medicine(db.Model):
  """Medicine prescription with reminder schedule."""
  __tablename__ = "medicines"

  id = db.Column(db.Integer, primary_key=True)
  user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
  name = db.Column(db.String(120), nullable=False)
  dosage = db.Column(db.String(80), nullable=False)
  reminder_time = db.Column(db.String(10), nullable=False)  # HH:MM format
  notes = db.Column(db.Text, default="")
  is_active = db.Column(db.Boolean, default=True)
  created_at = db.Column(db.DateTime, default=datetime.utcnow)

  history = db.relationship("MedicineHistory", backref="medicine", lazy=True, cascade="all, delete-orphan")


class MedicineHistory(db.Model):
  """Daily medicine intake log for adherence tracking."""
  __tablename__ = "medicine_history"

  id = db.Column(db.Integer, primary_key=True)
  user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
  medicine_id = db.Column(db.Integer, db.ForeignKey("medicines.id"), nullable=False)
  scheduled_date = db.Column(db.Date, nullable=False, default=date.today)
  status = db.Column(db.String(20), nullable=False, default="pending")  # taken, missed, pending
  recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
