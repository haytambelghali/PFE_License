import os  # Importation du module os pour la vérification de chemins de fichier
import sys  # Importation du module sys pour la gestion des arguments de ligne de commande
import pandas as pd  # Importation de pandas pour la manipulation des tableaux de données

from data_preprocessing import preprocess_log  # Importation de la fonction de pré-traitement des logs
from anomaly_detection import detect_anomalies  # Importation de la fonction de détection d'anomalies
from visualize import plot_anomaly_distribution, plot_isolation_forest_results  # Import visualization functions
from sklearn.model_selection import train_test_split
import numpy as np

def main():  # Définition de la fonction principale du programme
    # Get log file path from command line argument
    if len(sys.argv) > 1:  # Vérifie si un chemin de fichier est passé en argument
        log_path = sys.argv[1]  # Récupère le chemin du fichier à analyser
    else:
        print("No log file path provided. Exiting.")  # Informe qu'aucun chemin n'a été fourni
        return  # Termine le programme

    if not os.path.exists(log_path):  # Vérifie si le fichier existe
        print(f"Log file not found: {log_path}")  # Informe si le fichier est introuvable
        return  # Termine le programme

    # Preprocess log to extract features
    df_features = preprocess_log(log_path)  # Appelle la fonction de pré-traitement pour créer le jeu de caractéristiques
    if df_features.empty:  # Vérifie si le jeu de données est vide après le pré-traitement
        print("No data after preprocessing. Exiting.")  # Informe qu'aucune donnée n'a été produite
        return  # Termine le programme

    # Detect anomalies using Isolation Forest
    df_anomalies = detect_anomalies(df_features)  # Détecte les anomalies à partir des caractéristiques extraites

    # Prepare train/test split for visualization
    X = df_features.values
    # Convert anomaly labels: normal=1, anomaly=-1 to 1 and 0 respectively
    y = np.where(df_anomalies['anomaly'].values == 1, 1, 0)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

    # Visualize anomaly distribution
    plot_anomaly_distribution(df_anomalies)  # Existing visualization

    # Visualize Isolation Forest results with scatter plots
    plot_isolation_forest_results(X_train, y_train, X_test, y_test)
    # Visualize combined plots including anomaly distribution and Isolation Forest results
    from visualize import plot_combined_visualizations
    plot_combined_visualizations(df_anomalies, X_train, y_train, X_test, y_test)


if __name__ == "__main__":  # Point d'entrée du programme
    main()  # Appelle la fonction principale
