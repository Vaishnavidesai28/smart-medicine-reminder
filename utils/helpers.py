"""Helper functions for adherence stats and chart data."""
from datetime import date, timedelta
from collections import defaultdict

from model import Medicine, MedicineHistory, db


def ensure_today_history(user_id):
  """Create pending history entries for today's active medicines."""
  today = date.today()
  medicines = Medicine.query.filter_by(user_id=user_id, is_active=True).all()

  for med in medicines:
    exists = MedicineHistory.query.filter_by(
      user_id=user_id,
      medicine_id=med.id,
      scheduled_date=today,
    ).first()
    if not exists:
      db.session.add(
        MedicineHistory(
          user_id=user_id,
          medicine_id=med.id,
          scheduled_date=today,
          status="pending",
        )
      )
  db.session.commit()


def get_adherence_stats(user_id, days=30):
  """Calculate adherence percentage and missed count."""
  start_date = date.today() - timedelta(days=days)
  records = MedicineHistory.query.filter(
    MedicineHistory.user_id == user_id,
    MedicineHistory.scheduled_date >= start_date,
  ).all()

  total = len(records)
  if total == 0:
    return {"percentage": 0, "taken": 0, "missed": 0, "pending": 0, "total": 0}

  taken = sum(1 for r in records if r.status == "taken")
  missed = sum(1 for r in records if r.status == "missed")
  pending = sum(1 for r in records if r.status == "pending")
  percentage = round((taken / total) * 100, 1) if total else 0

  return {
    "percentage": percentage,
    "taken": taken,
    "missed": missed,
    "pending": pending,
    "total": total,
  }


def get_today_medicines(user_id):
  """Return today's medicine list with status."""
  ensure_today_history(user_id)
  today = date.today()
  medicines = Medicine.query.filter_by(user_id=user_id, is_active=True).all()
  result = []

  for med in medicines:
    history = MedicineHistory.query.filter_by(
      user_id=user_id,
      medicine_id=med.id,
      scheduled_date=today,
    ).first()
    result.append({
      "medicine": med,
      "status": history.status if history else "pending",
      "history_id": history.id if history else None,
    })
  return result


def get_missed_today(user_id):
  """List medicines missed today."""
  today = date.today()
  return MedicineHistory.query.filter_by(
    user_id=user_id,
    scheduled_date=today,
    status="missed",
  ).all()


def get_chart_data(user_id, days=7):
  """Weekly adherence data for dashboard charts."""
  labels = []
  taken_data = []
  missed_data = []

  for i in range(days - 1, -1, -1):
    day = date.today() - timedelta(days=i)
    records = MedicineHistory.query.filter_by(
      user_id=user_id,
      scheduled_date=day,
    ).all()
    taken = sum(1 for r in records if r.status == "taken")
    missed = sum(1 for r in records if r.status == "missed")
    labels.append(day.strftime("%a %d"))
    taken_data.append(taken)
    missed_data.append(missed)

  return {"labels": labels, "taken": taken_data, "missed": missed_data}


def get_ml_features(user):
  """Extract features from user data for ML prediction."""
  stats = get_adherence_stats(user.id, days=30)
  medicines_per_day = Medicine.query.filter_by(user_id=user.id, is_active=True).count()
  missed_count = stats["missed"]

  return {
    "age": user.age or 30,
    "missed_count": missed_count,
    "medicines_per_day": max(medicines_per_day, 1),
    "adherence_history": stats["percentage"],
  }


def get_report_data(user_id, days=30):
  """Build health report data for charts and tables."""
  start_date = date.today() - timedelta(days=days - 1)
  labels = []
  adherence_line = []
  daily_records = []

  for i in range(days):
    day = start_date + timedelta(days=i)
    records = MedicineHistory.query.filter_by(
      user_id=user_id,
      scheduled_date=day,
    ).all()
    taken = sum(1 for r in records if r.status == "taken")
    missed = sum(1 for r in records if r.status == "missed")
    total = len(records)
    pct = round((taken / total) * 100, 1) if total else 0

    labels.append(day.strftime("%d %b"))
    adherence_line.append(pct)
    daily_records.append({
      "date": day,
      "date_str": day.strftime("%Y-%m-%d"),
      "taken": taken,
      "missed": missed,
      "pending": sum(1 for r in records if r.status == "pending"),
      "total": total,
      "percentage": pct,
    })

  medicines = Medicine.query.filter_by(user_id=user_id).all()
  med_breakdown = []
  for med in medicines:
    records = MedicineHistory.query.filter(
      MedicineHistory.user_id == user_id,
      MedicineHistory.medicine_id == med.id,
      MedicineHistory.scheduled_date >= start_date,
    ).all()
    total = len(records)
    taken = sum(1 for r in records if r.status == "taken")
    med_breakdown.append({
      "name": med.name,
      "dosage": med.dosage,
      "taken": taken,
      "missed": sum(1 for r in records if r.status == "missed"),
      "total": total,
      "percentage": round((taken / total) * 100, 1) if total else 0,
    })

  stats = get_adherence_stats(user_id, days=days)
  return {
    "labels": labels,
    "adherence_line": adherence_line,
    "daily_records": list(reversed(daily_records)),
    "med_breakdown": med_breakdown,
    "stats": stats,
    "days": days,
  }


def seed_demo_history(user_id, days=14):
  """Seed sample history for new users (demo data)."""
  import random
  from model import Medicine

  medicines = Medicine.query.filter_by(user_id=user_id).all()
  if not medicines:
    return

  for i in range(1, days + 1):
    day = date.today() - timedelta(days=i)
    for med in medicines:
      exists = MedicineHistory.query.filter_by(
        user_id=user_id,
        medicine_id=med.id,
        scheduled_date=day,
      ).first()
      if exists:
        continue
      status = random.choices(["taken", "missed"], weights=[0.75, 0.25])[0]
      db.session.add(
        MedicineHistory(
          user_id=user_id,
          medicine_id=med.id,
          scheduled_date=day,
          status=status,
        )
      )
  db.session.commit()
