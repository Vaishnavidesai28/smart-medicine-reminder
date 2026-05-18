# Smart Medicine Reminder and Adherence Prediction System

A complete Flask web application for medicine reminders, adherence tracking, and ML-based adherence prediction using Random Forest Classifier.

## Features

- User registration, login, logout with password hashing
- Dashboard with today's medicines, adherence %, missed doses, and charts
- Medicine CRUD with dosage and reminder time
- Desktop notifications (Plyer) with background scheduler (Schedule)
- SQLite database with SQLAlchemy (Users, Medicines, MedicineHistory)
- ML prediction: Adherent / Non-Adherent using scikit-learn
- Risk level classification: Low / Medium / High
- Health reports page with trend charts and printable logs

## Project Structure

```
Skilldev/
├── app.py                 # Main Flask application
├── model.py               # SQLAlchemy database models
├── config.py              # Configuration
├── requirements.txt
├── database/              # SQLite database file
├── ml/
│   ├── generate_dataset.py
│   ├── train_model.py
│   ├── predict.py
│   ├── adherence_dataset.csv
│   └── adherence_model.pkl
├── services/
│   └── reminder_service.py
├── utils/
│   └── helpers.py
├── templates/             # HTML templates
└── static/css/            # Stylesheets
```

## Installation

### Prerequisites

- Python 3.10 or higher
- pip

### Steps

1. **Open terminal** in the project folder:

```bash
cd d:\Projects\Skilldev
```

2. **Create virtual environment** (recommended):

```bash
python -m venv venv
venv\Scripts\activate
```

3. **Install dependencies**:

```bash
pip install -r requirements.txt
```

4. **Generate sample dataset and train ML model** (optional — runs automatically on first start):

```bash
python ml/generate_dataset.py
python ml/train_model.py
```

## Run Commands

```bash
python app.py
```

Open browser: **http://127.0.0.1:5000**

### Demo Flow (for viva)

1. Register a new account (enter age for ML features)
2. Login
3. Click **Load Demo Data** on dashboard
4. Mark medicines as taken/missed
5. View charts on dashboard
6. Open **ML Prediction** page to see adherence classification and risk level
7. Open **Reports** for 30-day trend charts and daily intake logs
8. Add/edit medicines from **Medicines** menu

## Database Tables

| Table | Description |
|-------|-------------|
| users | User accounts with hashed passwords |
| medicines | Medicine name, dosage, reminder time |
| medicine_history | Daily intake logs (taken/missed/pending) |

## Machine Learning

| Item | Detail |
|------|--------|
| Algorithm | Random Forest Classifier |
| Features | Age, missed count, medicines per day, adherence history % |
| Output | Adherent (1) or Non-Adherent (0) |
| Risk Level | Low / Medium / High (rule + ML hybrid) |
| Model file | `ml/adherence_model.pkl` |
| Dataset | `ml/adherence_dataset.csv` (500 synthetic samples) |

## Reminder System

- Background thread checks reminder times every minute
- Plyer sends Windows desktop notifications when reminder time matches
- Set medicine reminder time in 24-hour format (e.g. `08:00`)

## Viva Explanation Points

1. **Flask** handles routing, sessions, and templates
2. **Flask-Login** manages authenticated sessions
3. **Werkzeug** hashes passwords securely
4. **SQLAlchemy** maps Python classes to SQLite tables
5. **Random Forest** learns patterns from synthetic patient data
6. **pickle** saves/loads the trained model
7. **Chart.js** renders adherence charts on dashboard
8. **schedule + threading** runs reminders without blocking the web server

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Notifications not showing | Allow notifications in Windows settings; keep app running |
| ML model error | Run `python ml/train_model.py` manually |
| Port in use | Change port in `app.py`: `app.run(port=5001)` |

## Tech Stack

Flask, Flask-SQLAlchemy, Flask-Login, SQLite, scikit-learn, pandas, Plyer, Schedule, Bootstrap 5, Chart.js
