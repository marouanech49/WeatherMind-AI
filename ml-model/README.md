WeatherMind-AI/
│
├── ml-model/                         # Partie Machine Learning (Python)
│   │
│   ├── data/
│   │   ├── raw/                      # Données météo originales
│   │   └── processed/                # Données nettoyées
│   │
│   ├── notebooks/
│   │   └── exploration.ipynb         # Analyse exploratoire
│   │
│   ├── src/
│   │   ├── collect_data.py           # Collecte Open-Meteo
│   │   ├── preprocessing.py          # Nettoyage des données
│   │   ├── feature_engineering.py    # Création des variables
│   │   ├── prepare_dataset.py        # Création des cibles à prédire
│   │   ├── train_rf.py               # Entraînement Random Forest
│   │   ├── train_xgboost.py          # Entraînement XGBoost
│   │   ├── train_lstm.py             # Entraînement LSTM
│   │   ├── evaluate.py               # Évaluation des modèles
│   │   └── predict.py                # Génération des prévisions
│   │
│   ├── models/
│   │   ├── temperature_rf.pkl
│   │   ├── humidity_rf.pkl
│   │   ├── precipitation_rf.pkl
│   │   ├── wind_speed_rf.pkl
│   │   └── feature_columns.pkl
│   │
│   ├── requirements.txt
│   └── README.md
│
├── python-api/                       # API des modèles ML (FastAPI)
│   │
│   ├── app/
│   │   ├── main.py                   # Point d'entrée
│   │   ├── routes/
│   │   │   └── prediction.py         # Endpoint de prédiction
│   │   ├── schemas/
│   │   │   └── weather_schema.py     # Validation des entrées/sorties
│   │   ├── services/
│   │   │   └── prediction_service.py # Chargement et exécution des modèles
│   │   └── config.py                 # Configuration
│   │
│   ├── requirements.txt
│   └── Dockerfile
│
├── java-backend/                     # Backend principal (Eclipse)
│   │
│   ├── src/main/java/com/weathermind/
│   │   ├── WeatherApplication.java
│   │   │
│   │   ├── controller/
│   │   │   ├── WeatherController.java
│   │   │   ├── PredictionController.java
│   │   │   └── UserController.java
│   │   │
│   │   ├── service/
│   │   │   ├── WeatherService.java
│   │   │   ├── PythonMLService.java
│   │   │   ├── AzureStorageService.java
│   │   │   └── PredictionService.java
│   │   │
│   │   ├── repository/
│   │   │   ├── UserRepository.java
│   │   │   └── PredictionRepository.java
│   │   │
│   │   ├── entity/
│   │   │   ├── User.java
│   │   │   └── Prediction.java
│   │   │
│   │   ├── dto/
│   │   │   ├── WeatherDTO.java
│   │   │   └── PredictionDTO.java
│   │   │
│   │   └── config/
│   │       ├── RestClientConfig.java
│   │       └── AzureConfig.java
│   │
│   ├── src/main/resources/
│   │   └── application.properties
│   │
│   └── pom.xml
│
├── frontend/                         # Interface utilisateur
│   ├── index.html
│   ├── pages/
│   │   ├── dashboard.html
│   │   ├── predictions.html
│   │   ├── history.html
│   │   └── model-performance.html
│   │
│   ├── css/
│   │   └── style.css
│   │
│   └── js/
│       ├── dashboard.js
│       ├── predictions.js
│       └── charts.js
│
├── database/
│   └── schema.sql
│
├── docs/
│   ├── architecture.md
│   └── api-documentation.md
│
├── .gitignore
└── README.md