"""
WeatherMind AI
Predictions 24 h a partir des donnees FRAICHES de l'API Open-Meteo.

Aucun CSV n'est lu ni modifie : les observations des 4 derniers jours sont
telechargees, transformees en features puis donnees aux memes modeles que predict.py.

Usage (depuis ml-model) :
    python src/predict_live.py
"""

from live_data import load_live_data
from predict import main

if __name__ == "__main__":
    main(load_live_data)
