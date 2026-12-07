
"""
WeatherMind AI
Preprocessing des données météorologiques.

Input:
    data/raw/fes_weather.csv

Output:
    data/processed/weather_clean.csv
"""

import logging
from pathlib import Path

import pandas as pd


# =====================================================
# 1. CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "fes_weather.csv"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = PROCESSED_DIR / "weather_clean.csv"


# Colonnes météorologiques utilisées dans le projet
WEATHER_COLUMNS = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
    "surface_pressure",
]

REQUIRED_COLUMNS = [
    "time",
    *WEATHER_COLUMNS,
]


# =====================================================
# 2. LOGGING
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# =====================================================
# 3. CHARGEMENT DES DONNEES
# =====================================================

def load_data():

    logger.info("Loading raw weather data...")

    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"Raw data file not found: {RAW_FILE}\n"
            "Run collect_data.py first."
        )

    df = pd.read_csv(RAW_FILE)

    if df.empty:
        raise ValueError("The raw dataset is empty.")

    # Vérification des colonnes nécessaires
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    logger.info(f"Loaded {len(df)} rows.")

    return df


# =====================================================
# 4. NETTOYAGE DES DONNEES
# =====================================================

def clean_data(df):

    logger.info("Starting data cleaning...")

    df = df.copy()

    # Conversion de la date
    df["time"] = pd.to_datetime(
        df["time"],
        errors="coerce"
    )

    # Supprimer les dates invalides
    invalid_dates = df["time"].isna().sum()

    if invalid_dates:
        logger.warning(
            f"Removing {invalid_dates} rows with invalid dates."
        )

        df = df.dropna(subset=["time"])

    # Trier les données chronologiquement
    df = df.sort_values("time")

    # Supprimer les doublons
    duplicates = df.duplicated(subset=["time"]).sum()

    if duplicates:
        logger.warning(
            f"Removing {duplicates} duplicate timestamps."
        )

        df = df.drop_duplicates(
            subset=["time"],
            keep="last"
        )

    # Conversion des variables météo en valeurs numériques
    for col in WEATHER_COLUMNS:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # Remplacer les valeurs physiquement impossibles
    invalid_ranges = {
        "relative_humidity_2m": (0, 100),
        "precipitation": (0, None),
        "wind_speed_10m": (0, None),
        "surface_pressure": (0, None),
        "temperature_2m": (-80, 60),
    }

    for col, (minimum, maximum) in invalid_ranges.items():

        invalid_mask = pd.Series(
            False,
            index=df.index
        )

        if minimum is not None:
            invalid_mask |= df[col] < minimum

        if maximum is not None:
            invalid_mask |= df[col] > maximum

        invalid_count = invalid_mask.sum()

        if invalid_count:
            logger.warning(
                f"{invalid_count} invalid values found in {col}."
            )

            df.loc[invalid_mask, col] = pd.NA

    # Afficher les valeurs manquantes avant traitement
    logger.info("Missing values before treatment:")

    logger.info(
        "\n" + str(df[WEATHER_COLUMNS].isna().sum())
    )

    # Traitement causal des valeurs manquantes :
    # on utilise uniquement une valeur précédente.
    #
    # Limit=3 signifie : maximum 3 heures consécutives.
    # On ne remplit pas les longues périodes manquantes.

    df[WEATHER_COLUMNS] = df[
        WEATHER_COLUMNS
    ].ffill(limit=3)

    # Supprimer les lignes contenant encore des valeurs manquantes
    rows_before = len(df)

    df = df.dropna(
        subset=WEATHER_COLUMNS
    )

    rows_removed = rows_before - len(df)

    logger.info(
        f"Removed {rows_removed} rows with unresolved missing values."
    )

    # Vérifier les intervalles horaires
    df = df.reset_index(drop=True)

    time_difference = df["time"].diff()

    irregular_intervals = (
        time_difference.notna()
        & (time_difference != pd.Timedelta(hours=1))
    ).sum()

    if irregular_intervals:
        logger.warning(
            f"Found {irregular_intervals} irregular hourly intervals."
        )

    logger.info(
        f"Cleaning completed: {len(df)} rows remaining."
    )

    return df


# =====================================================
# 5. SAUVEGARDE DES DONNEES
# =====================================================

def save_data(df):

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8"
    )

    logger.info(
        f"Cleaned dataset saved to: {OUTPUT_FILE}"
    )


# =====================================================
# 6. RAPPORT DE NETTOYAGE
# =====================================================

def display_report(df):

    print("\n" + "=" * 60)
    print("       WEATHERMIND AI - PREPROCESSING REPORT")
    print("=" * 60)

    print(f"\nTotal observations : {len(df)}")

    print(f"Start date         : {df['time'].min()}")
    print(f"End date           : {df['time'].max()}")

    print("\nMissing values after cleaning:")

    print(
        df[WEATHER_COLUMNS].isna().sum()
    )

    print("\nStatistical summary:")

    print(
        df[WEATHER_COLUMNS].describe().round(2)
    )

    print("\nFirst 5 cleaned observations:")

    print(
        df.head()
    )

    print("\nOutput file:")

    print(OUTPUT_FILE)

    print("\n" + "=" * 60)


# =====================================================
# 7. MAIN
# =====================================================

def main():

    logger.info("Starting preprocessing pipeline...")

    df = load_data()

    df_clean = clean_data(df)

    if df_clean.empty:
        raise ValueError(
            "No data remaining after preprocessing."
        )

    save_data(df_clean)

    display_report(df_clean)

    logger.info(
        "Preprocessing pipeline completed successfully."
    )


if __name__ == "__main__":
    main()
