"""
WeatherMind AI - python-api
Construit les features de prediction directement a partir de l'API Open-Meteo.

Module autonome (n'importe rien de ml-model) : il reproduit exactement
preprocessing.clean_data() et feature_engineering.py, donc les colonnes sont
celles de weather_features.csv.

Historique : les lags / moyennes glissantes de 24 h consomment ~25 h et le LSTM lit
24 lignes de features -> il faut au moins ~50 h. On telecharge 4 jours (96 h).
"""

import numpy as np
import pandas as pd
import requests

# Memes parametres que ml-model/src/collect_data.py
LATITUDE = 34.03
LONGITUDE = -5.00
DATA_TIMEZONE = "Africa/Casablanca"
API_URL = "https://api.open-meteo.com/v1/forecast"

PAST_DAYS = 4
REQUEST_TIMEOUT_SECONDS = 20
SEQUENCE_LENGTH = 24
MIN_FEATURE_ROWS = SEQUENCE_LENGTH + 2

WEATHER_COLUMNS = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
    "surface_pressure",
]

# Memes valeurs que feature_engineering.py
LAG_HOURS = [1, 2, 3, 6, 12, 24]
ROLLING_WINDOWS = [3, 6, 12, 24]

# Memes bornes que preprocessing.py
INVALID_RANGES = {
    "relative_humidity_2m": (0, 100),
    "precipitation": (0, None),
    "wind_speed_10m": (0, None),
    "surface_pressure": (0, None),
    "temperature_2m": (-80, 60),
}

MONTH_TO_SEASON = {
    12: "winter", 1: "winter", 2: "winter",
    3: "spring", 4: "spring", 5: "spring",
    6: "summer", 7: "summer", 8: "summer",
    9: "autumn", 10: "autumn", 11: "autumn",
}


# ---------------------------------------------------------
# 1. Telechargement
# ---------------------------------------------------------

def current_local_hour():
    """Heure pleine actuelle (fuseau des donnees), sans fuseau attache."""
    return pd.Timestamp.now(tz=DATA_TIMEZONE).floor("h").tz_localize(None)


def fetch_recent_observations(past_days=PAST_DAYS):
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "hourly": ",".join(WEATHER_COLUMNS),
        "timezone": DATA_TIMEZONE,
        "past_days": past_days,
        "forecast_days": 1,
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
    }

    response = requests.get(API_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
    response.raise_for_status()

    data = response.json()
    if "hourly" not in data:
        raise ValueError("Hourly data not found in Open-Meteo response.")

    df = pd.DataFrame(data["hourly"])
    df["time"] = pd.to_datetime(df["time"])

    return df[["time", *WEATHER_COLUMNS]].sort_values("time").reset_index(drop=True)


def trim_to_last_complete(raw, now):
    """Garde les heures <= maintenant, jusqu'a la derniere heure complete."""
    raw = raw[raw["time"] <= now].reset_index(drop=True)

    complete = raw[WEATHER_COLUMNS].notna().all(axis=1)
    if not complete.any():
        raise ValueError("Aucune heure complete recue d'Open-Meteo.")

    return raw.loc[: complete[complete].index.max()].reset_index(drop=True)


# ---------------------------------------------------------
# 2. Nettoyage (equivalent de preprocessing.clean_data)
# ---------------------------------------------------------

def clean_observations(raw):
    df = raw.copy()

    df["time"] = pd.to_datetime(df["time"], errors="coerce")
    df = df.dropna(subset=["time"]).sort_values("time")
    df = df.drop_duplicates(subset=["time"], keep="last")

    for column in WEATHER_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    for column, (minimum, maximum) in INVALID_RANGES.items():
        invalid = pd.Series(False, index=df.index)
        if minimum is not None:
            invalid |= df[column] < minimum
        if maximum is not None:
            invalid |= df[column] > maximum
        df.loc[invalid, column] = np.nan

    # Traitement causal : on ne remplit que vers l'avant, 3 heures maximum.
    df[WEATHER_COLUMNS] = df[WEATHER_COLUMNS].ffill(limit=3)
    df = df.dropna(subset=WEATHER_COLUMNS).reset_index(drop=True)

    differences = df["time"].diff().dropna()
    if (differences != pd.Timedelta(hours=1)).any():
        raise ValueError(
            "Les donnees Open-Meteo contiennent des heures manquantes ou irregulieres."
        )

    return df


# ---------------------------------------------------------
# 3. Features (equivalent de feature_engineering.py)
# ---------------------------------------------------------

def add_features(df):
    df = df.copy()

    df["hour"] = df["time"].dt.hour
    df["day"] = df["time"].dt.day
    df["month"] = df["time"].dt.month
    df["day_of_week"] = df["time"].dt.dayofweek
    df["season"] = df["month"].map(MONTH_TO_SEASON)

    df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24)
    df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24)
    df["month_sin"] = np.sin(2 * np.pi * (df["month"] - 1) / 12)
    df["month_cos"] = np.cos(2 * np.pi * (df["month"] - 1) / 12)
    df["day_of_week_sin"] = np.sin(2 * np.pi * df["day_of_week"] / 7)
    df["day_of_week_cos"] = np.cos(2 * np.pi * df["day_of_week"] / 7)

    for column in WEATHER_COLUMNS:
        for lag in LAG_HOURS:
            df[f"{column}_lag_{lag}"] = df[column].shift(lag)

    for column in WEATHER_COLUMNS:
        previous_values = df[column].shift(1)
        for window in ROLLING_WINDOWS:
            df[f"{column}_rolling_mean_{window}"] = previous_values.rolling(window=window).mean()
            df[f"{column}_rolling_std_{window}"] = previous_values.rolling(window=window).std()

    return df.dropna().reset_index(drop=True)


# ---------------------------------------------------------
# 4. Point d'entree
# ---------------------------------------------------------

def build_live_dataset(now=None):
    """Renvoie un DataFrame au meme format que weather_features.csv (dernieres heures)."""
    now = current_local_hour() if now is None else now

    raw = trim_to_last_complete(fetch_recent_observations(), now)
    df = add_features(clean_observations(raw))

    if len(df) < MIN_FEATURE_ROWS:
        raise ValueError(
            f"Seulement {len(df)} lignes de features disponibles "
            f"(minimum {MIN_FEATURE_ROWS})."
        )

    recent_steps = df["time"].tail(SEQUENCE_LENGTH).diff().dropna()
    if not (recent_steps == pd.Timedelta(hours=1)).all():
        raise ValueError("Les 24 dernieres observations ne sont pas continues.")

    return df
