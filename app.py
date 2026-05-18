"""
Smart Medicine Reminder and Adherence Prediction System
Main Flask application entry point.
"""
import os
from datetime import date

from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user

from config import Config
from model import db, User, Medicine, MedicineHistory
from utils.helpers import (
  get_adherence_stats,
  get_today_medicines,
  get_missed_today,
  get_chart_data,
  get_ml_features,
  get_report_data,
  ensure_today_history,
  seed_demo_history,
)
from ml.predict import predict_adherence
from services.reminder_service import start_reminder_scheduler


def create_app():
  """Application factory."""
  app = Flask(__name__)
  app.config.from_object(Config)

  # Ensure database folder exists
  os.makedirs(os.path.join(app.root_path, "database"), exist_ok=True)

  db.init_app(app)

  login_manager = LoginManager()
  login_manager.login_view = "login"
  login_manager.login_message_category = "info"
  login_manager.init_app(app)

  @login_manager.user_loader
  def load_user(user_id):
    return db.session.get(User, int(user_id))

  # Register routes
  register_routes(app)

  with app.app_context():
    db.create_all()
    _ensure_ml_model()

  start_reminder_scheduler(app)
  return app


def _ensure_ml_model():
  """Train ML model if .pkl file does not exist."""
  if not os.path.exists(Config.ML_MODEL_PATH):
    from ml.train_model import train_and_save_model
    train_and_save_model()


def register_routes(app):
  """Define all Flask routes."""

  @app.route("/")
  def index():
    if current_user.is_authenticated:
      return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

  # ---------- Authentication ----------
  @app.route("/register", methods=["GET", "POST"])
  def register():
    if current_user.is_authenticated:
      return redirect(url_for("dashboard"))

    if request.method == "POST":
      username = request.form.get("username", "").strip()
      email = request.form.get("email", "").strip()
      password = request.form.get("password", "")
      age = request.form.get("age", 30, type=int)

      if not username or not email or not password:
        flash("All fields are required.", "danger")
        return render_template("register.html")

      if User.query.filter_by(username=username).first():
        flash("Username already exists.", "danger")
        return render_template("register.html")

      if User.query.filter_by(email=email).first():
        flash("Email already registered.", "danger")
        return render_template("register.html")

      user = User(username=username, email=email, age=age)
      user.set_password(password)
      db.session.add(user)
      db.session.commit()
      flash("Registration successful! Please log in.", "success")
      return redirect(url_for("login"))

    return render_template("register.html")

  @app.route("/login", methods=["GET", "POST"])
  def login():
    if current_user.is_authenticated:
      return redirect(url_for("dashboard"))

    if request.method == "POST":
      username = request.form.get("username", "").strip()
      password = request.form.get("password", "")

      user = User.query.filter_by(username=username).first()
      if user and user.check_password(password):
        login_user(user)
        flash(f"Welcome back, {user.username}!", "success")
        return redirect(url_for("dashboard"))

      flash("Invalid username or password.", "danger")

    return render_template("login.html")

  @app.route("/logout")
  @login_required
  def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))

  # ---------- User Profile ----------
  @app.route("/profile", methods=["GET", "POST"])
  @login_required
  def profile():
    if request.method == "POST":
      email = request.form.get("email", "").strip()
      age = request.form.get("age", type=int)

      if not email:
        flash("Email is required.", "danger")
        return redirect(url_for("profile"))

      existing = User.query.filter(User.email == email, User.id != current_user.id).first()
      if existing:
        flash("Email is already used by another account.", "danger")
        return redirect(url_for("profile"))

      current_user.email = email
      if age and 1 <= age <= 120:
        current_user.age = age
      db.session.commit()
      flash("Profile updated successfully.", "success")
      return redirect(url_for("profile"))

    stats = get_adherence_stats(current_user.id)
    medicine_count = Medicine.query.filter_by(
      user_id=current_user.id, is_active=True
    ).count()
    features = get_ml_features(current_user)
    ml_result = predict_adherence(**features)

    return render_template(
      "profile.html",
      stats=stats,
      medicine_count=medicine_count,
      ml_result=ml_result,
    )

  # ---------- Dashboard ----------
  @app.route("/dashboard")
  @login_required
  def dashboard():
    ensure_today_history(current_user.id)
    stats = get_adherence_stats(current_user.id)
    today_meds = get_today_medicines(current_user.id)
    missed = get_missed_today(current_user.id)
    chart = get_chart_data(current_user.id)
    features = get_ml_features(current_user)
    ml_result = predict_adherence(**features)

    return render_template(
      "dashboard.html",
      stats=stats,
      today_meds=today_meds,
      missed_count=len(missed),
      chart=chart,
      ml_result=ml_result,
    )

  # ---------- Medicine CRUD ----------
  @app.route("/medicines")
  @login_required
  def medicines():
    meds = Medicine.query.filter_by(user_id=current_user.id).order_by(Medicine.created_at.desc()).all()
    return render_template("medicines.html", medicines=meds)

  @app.route("/medicines/add", methods=["GET", "POST"])
  @login_required
  def add_medicine():
    if request.method == "POST":
      name = request.form.get("name", "").strip()
      dosage = request.form.get("dosage", "").strip()
      reminder_time = request.form.get("reminder_time", "").strip()
      notes = request.form.get("notes", "").strip()

      if not name or not dosage or not reminder_time:
        flash("Name, dosage, and reminder time are required.", "danger")
        return render_template("medicine_form.html", action="Add")

      med = Medicine(
        user_id=current_user.id,
        name=name,
        dosage=dosage,
        reminder_time=reminder_time,
        notes=notes,
      )
      db.session.add(med)
      db.session.commit()
      ensure_today_history(current_user.id)
      flash("Medicine added successfully.", "success")
      return redirect(url_for("medicines"))

    return render_template("medicine_form.html", action="Add", medicine=None)

  @app.route("/medicines/edit/<int:med_id>", methods=["GET", "POST"])
  @login_required
  def edit_medicine(med_id):
    med = Medicine.query.filter_by(id=med_id, user_id=current_user.id).first_or_404()

    if request.method == "POST":
      med.name = request.form.get("name", "").strip()
      med.dosage = request.form.get("dosage", "").strip()
      med.reminder_time = request.form.get("reminder_time", "").strip()
      med.notes = request.form.get("notes", "").strip()
      med.is_active = request.form.get("is_active") == "on"
      db.session.commit()
      flash("Medicine updated successfully.", "success")
      return redirect(url_for("medicines"))

    return render_template("medicine_form.html", action="Edit", medicine=med)

  @app.route("/medicines/delete/<int:med_id>", methods=["POST"])
  @login_required
  def delete_medicine(med_id):
    med = Medicine.query.filter_by(id=med_id, user_id=current_user.id).first_or_404()
    db.session.delete(med)
    db.session.commit()
    flash("Medicine deleted.", "info")
    return redirect(url_for("medicines"))

  # ---------- Mark medicine taken/missed ----------
  @app.route("/medicines/mark/<int:history_id>/<status>", methods=["POST"])
  @login_required
  def mark_medicine(history_id, status):
    if status not in ("taken", "missed"):
      flash("Invalid status.", "danger")
      return redirect(url_for("dashboard"))

    record = MedicineHistory.query.filter_by(
      id=history_id, user_id=current_user.id
    ).first_or_404()
    record.status = status
    db.session.commit()
    flash(f"Marked as {status}.", "success")
    return redirect(url_for("dashboard"))

  # ---------- Health Reports ----------
  @app.route("/reports")
  @login_required
  def reports():
    days = request.args.get("days", 30, type=int)
    days = min(max(days, 7), 90)
    report = get_report_data(current_user.id, days=days)
    features = get_ml_features(current_user)
    ml_result = predict_adherence(**features)
    return render_template(
      "reports.html",
      report=report,
      ml_result=ml_result,
      days=days,
    )

  # ---------- ML Prediction ----------
  @app.route("/predict")
  @login_required
  def predict_page():
    features = get_ml_features(current_user)
    result = predict_adherence(**features)
    return render_template("predict.html", result=result, features=features)

  @app.route("/api/predict")
  @login_required
  def api_predict():
    features = get_ml_features(current_user)
    result = predict_adherence(**features)
    return jsonify(result)

  @app.route("/train-model", methods=["POST"])
  @login_required
  def train_model_route():
    from ml.train_model import train_and_save_model
    train_and_save_model()
    flash("ML model retrained successfully.", "success")
    return redirect(url_for("predict_page"))

  # ---------- Demo seed ----------
  @app.route("/seed-demo", methods=["POST"])
  @login_required
  def seed_demo():
    """Add sample medicines and history for project demonstration."""
    if Medicine.query.filter_by(user_id=current_user.id).count() == 0:
      samples = [
        ("Paracetamol", "500mg", "08:00", "After breakfast"),
        ("Vitamin D", "1000 IU", "12:00", "With lunch"),
        ("Metformin", "250mg", "20:00", "After dinner"),
      ]
      for name, dosage, time_str, notes in samples:
        db.session.add(
          Medicine(
            user_id=current_user.id,
            name=name,
            dosage=dosage,
            reminder_time=time_str,
            notes=notes,
          )
        )
      db.session.commit()

    seed_demo_history(current_user.id)
    ensure_today_history(current_user.id)
    flash("Demo data loaded successfully.", "success")
    return redirect(url_for("dashboard"))


app = create_app()

if __name__ == "__main__":
  import threading
  import webbrowser

  # Open browser automatically (terminal links in IDE often don't work)
  def open_browser():
    webbrowser.open("http://127.0.0.1:5000")

  threading.Timer(1.5, open_browser).start()
  print("\n  >>> Open in browser: http://127.0.0.1:5000 <<<\n")
  app.run(debug=True, host="127.0.0.1", port=5000, use_reloader=False)
