"""
WeatherMind AI
Execute la chaine complete : donnees fraiches -> features -> predictions.

Usage (depuis la racine ml-model) :
    python src/run_pipeline.py
    python src/run_pipeline.py --max-age-hours 6
    python src/run_pipeline.py --allow-stale     # predit meme si les donnees sont anciennes
"""

import argparse
import subprocess
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
FEATURES_FILE = PROJECT_ROOT / "data" / "processed" / "weather_features.csv"
TIMEZONE = "Africa/Casablanca"

DATA_STEPS = ["update_data.py", "preprocessing.py", "feature_engineering.py"]
PREDICT_STEP = "predict.py"


def run_step(script):
    print(f"\n>>> {script}")
    result = subprocess.run([sys.executable, str(SRC_DIR / script)], cwd=PROJECT_ROOT)
    if result.returncode != 0:
        print(f"\nEchec de {script} (code {result.returncode}). Chaine interrompue.")
        sys.exit(result.returncode)


def data_age_hours():
    last = pd.read_csv(FEATURES_FILE, usecols=["time"])["time"].iloc[-1]
    last = pd.to_datetime(last)
    now = pd.Timestamp.now(tz=TIMEZONE).tz_localize(None)
    return last, (now - last) / pd.Timedelta(hours=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-age-hours", type=float, default=6.0)
    parser.add_argument("--allow-stale", action="store_true")
    args = parser.parse_args()

    for script in DATA_STEPS:
        run_step(script)

    last, age = data_age_hours()
    print(f"\nDerniere observation : {last} (il y a {age:.1f} h, heure de Fes)")

    if age > args.max_age_hours and not args.allow_stale:
        print(
            f"Donnees trop anciennes (> {args.max_age_hours} h). "
            "Predictions annulees. Utilise --allow-stale pour forcer."
        )
        sys.exit(2)

    run_step(PREDICT_STEP)
    print("\nChaine terminee : predictions a jour.")


if __name__ == "__main__":
    main()
