
from pathlib import Path
import logging

import pandas as pd
import matplotlib.pyplot as plt


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)

METRIC_FILES = {
    "Random Forest": MODELS_DIR / "rf_metrics.csv",
    "XGBoost": MODELS_DIR / "xgb_metrics.csv",
    "LSTM": MODELS_DIR / "lstm_metrics.csv",
}

REQUIRED_COLUMNS = [
    "dataset",
    "variable",
    "MAE",
    "RMSE",
    "R2",
]

MODEL_ORDER = [
    "Random Forest",
    "XGBoost",
    "LSTM",
]

VARIABLE_ORDER = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
]


# ============================================================
# 2. LOGGING
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# ============================================================
# 3. CHARGEMENT DES METRIQUES
# ============================================================

def load_metrics():

    all_results = []

    for model_name, file_path in METRIC_FILES.items():

        if not file_path.exists():
            logger.warning(
                "Fichier introuvable : %s",
                file_path
            )
            continue

        logger.info("Chargement : %s", file_path.name)

        df = pd.read_csv(file_path)

        missing_columns = [
            col for col in REQUIRED_COLUMNS
            if col not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Colonnes manquantes dans {file_path.name} : "
                f"{missing_columns}"
            )

        df = df[REQUIRED_COLUMNS].copy()

        df["model"] = model_name

        for metric in ["MAE", "RMSE", "R2"]:
            df[metric] = pd.to_numeric(
                df[metric],
                errors="coerce"
            )

        df = df.dropna(
            subset=["MAE", "RMSE", "R2"]
        )

        all_results.append(df)

    if not all_results:
        raise FileNotFoundError(
            "Aucun fichier de métriques disponible. "
            "Exécute d'abord les scripts train_rf.py, "
            "train_xgboost.py et train_lstm.py."
        )

    results = pd.concat(
        all_results,
        ignore_index=True
    )

    return results


# ============================================================
# 4. VERIFICATION DES RESULTATS
# ============================================================

def validate_metrics(results):

    expected_models = set(MODEL_ORDER)
    found_models = set(results["model"].unique())

    missing_models = expected_models - found_models

    if missing_models:
        logger.warning(
            "Modèles sans résultats : %s",
            sorted(missing_models)
        )

    expected_variables = set(VARIABLE_ORDER)
    found_variables = set(results["variable"].unique())

    missing_variables = expected_variables - found_variables

    if missing_variables:
        logger.warning(
            "Variables sans résultats : %s",
            sorted(missing_variables)
        )

    allowed_datasets = {"Validation", "Test"}

    unknown_datasets = (
        set(results["dataset"].unique()) - allowed_datasets
    )

    if unknown_datasets:
        raise ValueError(
            f"Types de datasets inconnus : {unknown_datasets}"
        )

    return results


# ============================================================
# 5. COMPARAISON DES MODELES
# ============================================================

def compare_models(results):

    comparison_path = (
        REPORTS_DIR / "model_comparison.csv"
    )

    results = results.copy()

    results["model"] = pd.Categorical(
        results["model"],
        categories=MODEL_ORDER,
        ordered=True
    )

    results["variable"] = pd.Categorical(
        results["variable"],
        categories=VARIABLE_ORDER,
        ordered=True
    )

    results = results.sort_values(
        ["dataset", "variable", "model"]
    )

    results.to_csv(
        comparison_path,
        index=False
    )

    logger.info(
        "Comparaison sauvegardée : %s",
        comparison_path
    )

    return results


# ============================================================
# 6. IDENTIFICATION DU MEILLEUR MODELE
# ============================================================

def find_best_models(results):

    test_results = results[
        results["dataset"] == "Test"
    ].copy()

    if test_results.empty:
        raise ValueError(
            "Aucun résultat de test disponible."
        )

    best_rows = []

    for variable in VARIABLE_ORDER:

        variable_results = test_results[
            test_results["variable"] == variable
        ].copy()

        if variable_results.empty:
            logger.warning(
                "Aucun résultat de test pour %s",
                variable
            )
            continue

        # La MAE la plus faible détermine le gagnant.
        best_row = variable_results.loc[
            variable_results["MAE"].idxmin()
        ]

        best_rows.append({
            "variable": variable,
            "best_model": str(best_row["model"]),
            "MAE": best_row["MAE"],
            "RMSE": best_row["RMSE"],
            "R2": best_row["R2"],
        })

    best_df = pd.DataFrame(best_rows)

    best_path = REPORTS_DIR / "best_models.csv"

    best_df.to_csv(
        best_path,
        index=False
    )

    logger.info(
        "Meilleurs modèles sauvegardés : %s",
        best_path
    )

    return best_df


# ============================================================
# 7. AFFICHAGE DES RESULTATS
# ============================================================

def display_results(results, best_df):

    print("\n" + "=" * 75)
    print("COMPARAISON DES MODELES - WEATHERMIND AI")
    print("=" * 75)

    test_results = results[
        results["dataset"] == "Test"
    ].copy()

    for variable in VARIABLE_ORDER:

        variable_results = test_results[
            test_results["variable"] == variable
        ]

        if variable_results.empty:
            continue

        print(f"\nVariable : {variable}")

        print(
            variable_results[
                ["model", "MAE", "RMSE", "R2"]
            ].to_string(
                index=False,
                float_format=lambda x: f"{x:.4f}"
            )
        )

    print("\n" + "=" * 75)
    print("MEILLEUR MODELE PAR VARIABLE (SELON LA MAE)")
    print("=" * 75)

    if not best_df.empty:
        print(
            best_df.to_string(
                index=False,
                float_format=lambda x: f"{x:.4f}"
            )
        )


# ============================================================
# 8. GENERATION DES GRAPHIQUES
# ============================================================

def create_metric_charts(results):

    test_results = results[
        results["dataset"] == "Test"
    ].copy()

    metrics = {
        "MAE": "mae_comparison.png",
        "RMSE": "rmse_comparison.png",
        "R2": "r2_comparison.png",
    }

    for metric, filename in metrics.items():

        pivot_df = test_results.pivot(
            index="variable",
            columns="model",
            values=metric
        )

        pivot_df = pivot_df.reindex(
            index=VARIABLE_ORDER,
            columns=MODEL_ORDER
        )

        if pivot_df.empty or pivot_df.isna().all().all():
            logger.warning(
                "Pas assez de données pour le graphique %s",
                metric
            )
            continue

        ax = pivot_df.plot(
            kind="bar",
            figsize=(11, 6),
            width=0.8
        )

        ax.set_title(
            f"Comparaison des modèles - {metric}"
        )

        ax.set_xlabel("Variable météo")
        ax.set_ylabel(metric)

        ax.legend(
            title="Algorithme"
        )

        ax.tick_params(
            axis="x",
            rotation=20
        )

        ax.grid(
            axis="y",
            linestyle="--",
            alpha=0.4
        )

        plt.tight_layout()

        chart_path = REPORTS_DIR / filename

        plt.savefig(
            chart_path,
            dpi=150,
            bbox_inches="tight"
        )

        plt.close()

        logger.info(
            "Graphique sauvegardé : %s",
            chart_path
        )


# ============================================================
# 9. POINT D'ENTREE
# ============================================================

def main():

    logger.info("Début de l'évaluation des modèles")

    results = load_metrics()

    results = validate_metrics(results)

    results = compare_models(results)

    best_df = find_best_models(results)

    display_results(
        results,
        best_df
    )

    create_metric_charts(results)

    logger.info("=" * 60)
    logger.info("EVALUATION TERMINEE")
    logger.info("Rapports disponibles dans : %s", REPORTS_DIR)


if __name__ == "__main__":

    try:
        main()

    except Exception as error:
        logger.exception(
            "Erreur pendant l'évaluation : %s",
            error
        )
        raise
