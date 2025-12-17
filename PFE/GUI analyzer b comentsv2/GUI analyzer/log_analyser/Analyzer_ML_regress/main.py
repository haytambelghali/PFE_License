
import os  # Importe le module os pour les opérations système
import sys  # Importe le module sys pour interagir avec l’environnement d’exécution
import subprocess  # Permet d’exécuter des commandes système
import importlib  # Permet d’importer dynamiquement des modules

def install_and_import(package):  # Fonction pour installer un package s’il n’est pas déjà disponible
    try:
        return importlib.import_module(package)  # Tente d’importer le package
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])  # Installe le package via pip
        return importlib.import_module(package)  # Importe le package après installation

pd = install_and_import("pandas")  # Installe et importe pandas (bien qu’il soit déjà importé en dessous)

import pandas as pd  # Pour la manipulation des données tabulaires avec DataFrame
from parser import parse_logs_grouped_by_window  # Importe la fonction de parsing et regroupement des logs
from feature_engineering import feature_engineering  # Importe la fonction de transformation des données
from model import train_and_evaluate  # Importe la fonction de modélisation et évaluation

def main(log_file_path=None):  # Fonction principale prenant en option un chemin vers le fichier log

    if log_file_path is None:  # Si aucun chemin n’est donné
        print("No log file path provided, using default from config.")  # Affiche un message indiquant l’utilisation d’une config par défaut
    else:
        print(f"Using log file path: {log_file_path}")  # Affiche le chemin utilisé

    print("Parsing logs and grouping by time window...")  # Affiche le début de l’étape de parsing
    # Use smaller time window for finer granularity
    from config import TIME_WINDOW_MINUTES
    smaller_window = TIME_WINDOW_MINUTES / 10  # Reduce window size by factor of 10
    df = parse_logs_grouped_by_window(log_file_path, group_by_window=True, window_minutes=smaller_window)  # Parse les logs et les regroupe par fenêtre de temps
    print(f"Parsed {len(df)} time windows.")  # Affiche le nombre de fenêtres de temps obtenues
    print("DataFrame columns:", df.columns.tolist())  # Affiche les colonnes du DataFrame
    print("DataFrame sample:")  # Affiche un exemple de données
    print(df.head())  # Affiche les premières lignes du DataFrame

    if len(df) < 1:  # Lowered threshold to allow running with small amount of events
        print("Insufficient data for training. Need at least 1 time window.")  # Affiche un message d’erreur
        return  # Quitte la fonction

    print("Applying feature engineering...")  # Affiche le début du feature engineering
    df_features = feature_engineering(df)  # Applique la transformation des données

    print("Training and evaluating the regression model...")  # Affiche le début de l’étape de modélisation
    model = train_and_evaluate(df_features, target_column='error_count')  # Entraîne le modèle de régression linéaire

    # Anomaly detection based on residuals
    print("Performing anomaly detection...")  # Début de la détection d’anomalies
    y_true = df_features['error_count']  # Récupère les vraies valeurs de la cible
    y_pred = model.predict(df_features.drop(columns=['error_count']))  # Prédit les valeurs avec le modèle
    residuals = y_true - y_pred  # Calcule les résidus (écarts)
    threshold = residuals.mean() + 2 * residuals.std()  # Définit un seuil d’anomalie (moyenne + 2 écarts-types)
    anomalies = residuals[residuals > threshold]  # Identifie les résidus au-dessus du seuil comme anomalies
    print(f"Detected {len(anomalies)} anomalous time windows with high error counts.")  # Affiche le nombre d’anomalies détectées

    # Report anomalies
    if len(anomalies) > 0:  # Si des anomalies sont présentes
        print("Anomalous time windows:")  # Affiche les fenêtres anormales
        for idx in anomalies.index:  # Parcourt les indices des anomalies
            print(f"  Time window: {df.loc[idx, 'window_start']}, Residual: {anomalies[idx]:.2f}")  # Affiche chaque fenêtre avec son écart

    # Save anomaly report to file
    report_file = "anomaly_report.txt"  # Nom du fichier de rapport
    with open(report_file, "w") as f:  # Ouvre le fichier en écriture
        f.write("Anomaly Report - Time Windows with High Error Counts\n")  # Titre du rapport
        f.write("-----------------------------------------------------\n")  # Séparateur
        for idx in anomalies.index:  # Pour chaque anomalie détectée
            f.write(f"Time window: {df.loc[idx, 'window_start']}, Residual: {anomalies[idx]:.2f}\n")  # Écrit l’anomalie dans le fichier
    print(f"Anomaly report saved to {report_file}")  # Affiche que le fichier a été sauvegardé

if __name__ == "__main__":  # Si le fichier est exécuté directement (et non importé)
    log_file_path = sys.argv[1] if len(sys.argv) > 1 else None  # Récupère le chemin du fichier en argument ou None
    main(log_file_path)  # Appelle la fonction principale avec ce chemin
