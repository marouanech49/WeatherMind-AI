
"""
WeatherMind AI
Collecte des données météorologiques historiques depuis Open-Meteo.

Ville : Fès, Maroc
Fréquence : horaire
Format de sortie : CSV
"""

import logging
import time
from pathlib import Path

import pandas as pd
import requests


# =====================================================
# 1. CONFIGURATION
# =====================================================

LATITUDE = 34.03
LONGITUDE = -5.00

CITY = "Fes"
COUNTRY = "Morocco"
TIMEZONE = "Africa/Casablanca"

START_DATE = "2021-01-01"

# Date de fin : dernier jour terminé.
END_DATE = (
    pd.Timestamp.now(tz=TIMEZONE).normalize()
    - pd.Timedelta(days=1)
).strftime("%Y-%m-%d")

API_URL = "https://archive-api.open-meteo.com/v1/archive"

HOURLY_VARIABLES = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
    "surface_pressure",
]

# Chemins relatifs à ce fichier
PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

OUTPUT_FILE = RAW_DATA_DIR / "fes_weather.csv"


# =====================================================
# 2. LOGGING
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# =====================================================
# 3. COLLECTE DES DONNEES
# =====================================================

def collect_weather_data():

    logger.info("Starting weather data collection...")
    logger.info(f"City: {CITY}, {COUNTRY}")
    logger.info(f"Period: {START_DATE} to {END_DATE}")

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": START_DATE,
        "end_date": END_DATE,
        "hourly": ",".join(HOURLY_VARIABLES),
        "timezone": TIMEZONE,
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
    }

    try:
        response = requests.get(
            API_URL,
            params=params,
            timeout=60
        )

        response.raise_for_status()

        data = response.json()

        if "hourly" not in data:
            raise ValueError("Hourly data not found in API response.")

        hourly_data = data["hourly"]

        # Conversion JSON vers DataFrame
        df = pd.DataFrame(hourly_data)

        # Ajouter les informations géographiques
        df["city"] = CITY
        df["country"] = COUNTRY
        df["latitude"] = data["latitude"]
        df["longitude"] = data["longitude"]

        # Conversion de la date
        df["time"] = pd.to_datetime(df["time"])

        # Trier les observations chronologiquement
        df = df.sort_values("time")

        # Supprimer les doublons
        df = df.drop_duplicates(subset=["time"])

        # Réorganiser les colonnes
        columns = [
            "time",
            "city",
            "country",
            "latitude",
            "longitude",
            *HOURLY_VARIABLES,
        ]

        df = df[columns]

        return df

    except requests.exceptions.RequestException as error:
        logger.error(f"API request failed: {error}")
        raise

    except (ValueError, KeyError) as error:
        logger.error(f"Data processing failed: {error}")
        raise


# =====================================================
# 4. SAUVEGARDE CSV
# =====================================================

def save_data(df):

    RAW_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8"
    )

    logger.info(f"Data saved successfully: {OUTPUT_FILE}")


# =====================================================
# 5. STATISTIQUES
# =====================================================

def display_statistics(df):

    print("\n" + "=" * 55)
    print("       WEATHERMIND AI - DATA COLLECTION REPORT")
    print("=" * 55)

    print(f"\nCity             : {CITY}")
    print(f"Country          : {COUNTRY}")
    print(f"Start date       : {df['time'].min()}")
    print(f"End date         : {df['time'].max()}")
    print(f"Total observations: {len(df)}")

    print("\nMissing values:")
    print(df[HOURLY_VARIABLES].isnull().sum())

    print("\nWeather statistics:")
    print(df[HOURLY_VARIABLES].describe().round(2))

    print("\nFirst 5 observations:")
    print(df.head())

    print("\nOutput file:")
    print(OUTPUT_FILE)

    print("\n" + "=" * 55)


# =====================================================
# 6. MAIN
# =====================================================

def main():

    start_time = time.time()

    df = collect_weather_data()

    if df.empty:
        raise ValueError("No weather data received.")

    save_data(df)

    display_statistics(df)

    elapsed_time = time.time() - start_time

    logger.info(
        f"Collection completed in {elapsed_time:.2f} seconds."
    )


if __name__ == "__main__":
    main()
