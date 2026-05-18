"""Background reminder scheduler with desktop notifications."""
import threading
import time
from datetime import date

import schedule
from plyer import notification

# Flask app context is set when scheduler starts
_app = None


def _send_notification(title, message):
  """Show desktop notification using Plyer."""
  try:
    notification.notify(
      title=title,
      message=message,
      app_name="Smart Medicine Reminder",
      timeout=10,
    )
  except Exception as exc:
    print(f"Notification error: {exc}")


def _check_reminders():
  """Check all active medicines and notify users at reminder time."""
  if _app is None:
    return

    from model import db, Medicine, User

  with _app.app_context():
    current_time = time.strftime("%H:%M")
    medicines = Medicine.query.filter_by(is_active=True).all()

    for med in medicines:
      if med.reminder_time == current_time:
        user = db.session.get(User, med.user_id)
        username = user.username if user else "User"
        _send_notification(
          "Medicine Reminder",
          f"Hi {username}, time to take {med.name} ({med.dosage})",
        )


def _run_scheduler():
  """Run schedule loop in background thread."""
  schedule.every(1).minutes.do(_check_reminders)
  while True:
    schedule.run_pending()
    time.sleep(30)


def start_reminder_scheduler(app):
  """Start background reminder thread."""
  global _app
  _app = app
  thread = threading.Thread(target=_run_scheduler, daemon=True)
  thread.start()
  print("Reminder scheduler started.")
