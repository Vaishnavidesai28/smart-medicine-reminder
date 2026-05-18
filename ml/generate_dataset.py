"""Generate sample dataset for adherence prediction model training."""
import os
import random

import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_PATH = os.path.join(BASE_DIR, "ml", "adherence_dataset.csv")


def generate_sample_dataset(n_samples=500, seed=42):
  """
  Create synthetic patient adherence data.
  Features: age, missed_count, medicines_per_day, adherence_history (%)
  Target: adherent (1) or non-adherent (0)
  """
  random.seed(seed)
  np.random.seed(seed)

  rows = []
  for _ in range(n_samples):
    age = random.randint(18, 85)
    medicines_per_day = random.randint(1, 6)
    missed_count = random.randint(0, 30)
    adherence_history = round(random.uniform(40, 100), 2)

    # Rule-based label with noise for realistic ML training
    score = adherence_history - (missed_count * 1.5) - (medicines_per_day * 2) + (age * 0.05)
    adherent = 1 if score >= 55 else 0
    if random.random() < 0.08:
      adherent = 1 - adherent

    rows.append({
      "age": age,
      "missed_count": missed_count,
      "medicines_per_day": medicines_per_day,
      "adherence_history": adherence_history,
      "adherent": adherent,
    })

  df = pd.DataFrame(rows)
  os.makedirs(os.path.dirname(DATASET_PATH), exist_ok=True)
  df.to_csv(DATASET_PATH, index=False)
  print(f"Dataset saved to {DATASET_PATH} ({len(df)} rows)")
  return df


if __name__ == "__main__":
  generate_sample_dataset()
