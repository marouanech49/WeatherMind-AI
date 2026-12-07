"""
WeatherMind AI
Construit les features directement a partir de l'API Open-Meteo (sans passer par les CSV).

Reutilise EXACTEMENT les fonctions de preprocessing.py et feature_engineering.py,
donc les colonnes (et leur calcul) sont identiques a celles de weather_features.csv.

Historique necessaire : les lags (24 h) et les moyennes glissantes (24 h) consomment
~25 heures, et le LSTM lit 24 lignes de features -> au moins ~50 heures.
On telecharge 4 jours (96 h) pour avoir de la marge.
"""

import pandas as pd

import feature_engineering as fe
import preprocessing as pp
from update_data import HOURLY_VARIABLES, current_local_hour, fetch_recent

LIVE_PAST_DAYS = 4
SEQUENCE_LENGTH = 24
MIN_FEATURE_ROWS = SEQUENCE_LENGTH + 2


def trim_to_last_complete(raw, now):
    """Garde les heures <= maintenant, jusqu'a la derniere heure complete."""
    raw = raw[raw["time"] <= now].reset_index(drop=True)

    complete = raw[HOURLY_VARIABLES].notna().all(axis=1)
    if not complete.any():
        raise ValueError("Aucune heure complete recue de l'API.")

    return raw.loc[: complete[complete].index.max()].reset_index(drop=True)


def build_features(raw):
    """Meme enchainement que preprocessing.py puis feature_engineering.py."""
    clean = pp.clean_data(raw)

    fe.validate_hourly_frequency(clean)

    df = fe.create_time_features(clean)
    df = fe.create_lag_features(df)
    df = fe.create_rolling_features(df)
    df = fe.remove_incomplete_rows(df)

    return df


def load_live_data(now=None):
    """Remplace predict.load_latest_data() : meme format de DataFrame."""
    now = current_local_hour() if now is None else now

    raw = fetch_recent(LIVE_PAST_DAYS)
    raw = trim_to_last_complete(raw, now)

    df = build_features(raw)

    if len(df) < MIN_FEATURE_ROWS:
        raise ValueError(
            f"Seulement {len(df)} lignes de features disponibles "
            f"(minimum {MIN_FEATURE_ROWS}). Donnees de l'API insuffisantes."
        )

    last_times = df["time"].tail(SEQUENCE_LENGTH)
    if not (last_times.diff().dropna() == pd.Timedelta(hours=1)).all():
        raise ValueError(
            "Les 24 dernieres observations ne sont pas continues (pas d'une heure)."
        )

    return df.sort_values("time").reset_index(drop=True)
