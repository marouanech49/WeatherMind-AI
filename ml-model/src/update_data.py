"""
WeatherMind AI
Mise a jour incrementale des donnees brutes.

Probleme corrige : collect_data.py telecharge tout l'historique une seule fois
(jusqu'a "hier" au moment de l'execution) et n'est jamais relance, donc
weather_features.csv s'arrete a cette date et predict.py predit toujours
les 24 heures qui suivent la derniere ligne.

Ce script ajoute a data/raw/fes_weather.csv les heures manquantes jusqu'a l'heure
actuelle (heure de Fes), avec l'API Forecast d'Open-Meteo (parametre past_days),
car l'API Archive (ERA5) a quelques jours de retard.

Input / Output :
    data/raw/fes_weather.csv  (le fichier existant est complete, pas remplace)
"""

import logging
import math
import sys
from pathlib import Path

import pandas as pd
import requests


# =====================================================
# 1. CONFIGURATION (identique a collect_data.py)
# =====================================================

LATITUDE = 34.03
LONGITUDE = -5.00

CITY = "Fes"
COUNTRY = "Morocco"
TIMEZONE = "Africa/Casablanca"

API_URL = "https://api.open-meteo.com/v1/forecast"
MAX_PAST_DAYS = 92  # limite de l'API Forecast

HOURLY_VARIABLES = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
    "surface_pressure",
]

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "fes_weather.csv"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# =====================================================
# 2. OUTILS
# =====================================================

def current_local_hour():
    """Heure pleine actuelle a Fes, sans fuseau (meme convention que le CSV)."""
    return pd.Timestamp.now(tz=TIMEZONE).floor("h").tz_localize(None)


def load_existing():
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"{RAW_FILE} introuvable. Lance d'abord collect_data.py."
        )

    df = pd.read_csv(RAW_FILE)
    df["time"] = pd.to_datetime(df["time"], errors="coerce")

    return (
        df.dropna(subset=["time"])
        .sort_values("time")
        .drop_duplicates(subset=["time"])
        .reset_index(drop=True)
    )


def compute_past_days(last_time, now):
    """Nombre de jours passes a demander pour couvrir last_time + 1h."""
    days = (now.normalize() - last_time.normalize()).days + 1

    if days > MAX_PAST_DAYS:
        raise ValueError(
            f"{days} jours manquants : l'API Forecast ne fournit que "
            f"{MAX_PAST_DAYS} jours. Relance collect_data.py pour reconstruire "
            "l'historique complet."
        )

    return max(days, 1)


# =====================================================
# 3. TELECHARGEMENT
# =====================================================

def fetch_recent(past_days):
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "hourly": ",".join(HOURLY_VARIABLES),
        "timezone": TIMEZONE,
        "past_days": past_days,
        "forecast_days": 1,
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
    }

    response = requests.get(API_URL, params=params, timeout=60)
    response.raise_for_status()
    data = response.json()

    if "hourly" not in data:
        raise ValueError("Hourly data not found in API response.")

    df = pd.DataFrame(data["hourly"])
    df["time"] = pd.to_datetime(df["time"])
    df["city"] = CITY
    df["country"] = COUNTRY
    df["latitude"] = data.get("latitude", LATITUDE)
    df["longitude"] = data.get("longitude", LONGITUDE)

    columns = [
        "time", "city", "country", "latitude", "longitude", *HOURLY_VARIABLES,
    ]
    return df[columns].sort_values("time").reset_index(drop=True)


# =====================================================
# 4. FUSION
# =====================================================

def select_new_rows(existing, fetched, now):
    """Garde les heures posterieures a la derniere ligne et jusqu'a maintenant."""
    last_time = existing["time"].max()

    new = fetched[(fetched["time"] > last_time) & (fetched["time"] <= now)]
    new = new.reset_index(drop=True)

    # L'heure en cours peut ne pas etre complete : on coupe apres la derniere
    # ligne dont les 5 variables sont presentes.
    complete = new[HOURLY_VARIABLES].notna().all(axis=1)
    if not complete.any():
        return new.iloc[0:0]

    return new.loc[: complete[complete].index.max()]


def check_continuity(last_time, new):
    if new.empty:
        return

    expected = last_time + pd.Timedelta(hours=1)
    if new["time"].iloc[0] != expected:
        raise ValueError(
            f"Trou dans les donnees : attendu {expected}, "
            f"recu {new['time'].iloc[0]}."
        )

    steps = new["time"].diff().dropna()
    if not (steps == pd.Timedelta(hours=1)).all():
        raise ValueError("Les nouvelles lignes ne sont pas toutes horaires.")


def save_atomic(df):
    tmp_file = RAW_FILE.with_suffix(".csv.tmp")
    df.to_csv(tmp_file, index=False, encoding="utf-8")
    tmp_file.replace(RAW_FILE)


# =====================================================
# 5. MAIN
# =====================================================

def main():
    existing = load_existing()
    last_time = existing["time"].max()
    now = current_local_hour()

    logger.info(f"Derniere ligne du CSV brut : {last_time}")
    logger.info(f"Heure actuelle (Fes)       : {now}")

    if last_time >= now:
        logger.info("Donnees deja a jour.")
        return 0

    past_days = compute_past_days(last_time, now)
    logger.info(f"Telechargement (past_days={past_days})...")

    fetched = fetch_recent(past_days)
    new = select_new_rows(existing, fetched, now)

    if new.empty:
        logger.warning("Aucune nouvelle heure complete disponible pour le moment.")
        return 0

    check_continuity(last_time, new)

    updated = pd.concat([existing, new], ignore_index=True)
    save_atomic(updated)

    logger.info(
        f"{len(new)} heures ajoutees : {new['time'].iloc[0]} -> {new['time'].iloc[-1]}"
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        logger.error(f"Mise a jour impossible : {error}")
        sys.exit(1)
