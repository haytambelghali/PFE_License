from scripts.install_utils import install_and_import  # Fonction personnalisée pour installer et importer dynamiquement des modules

sys = install_and_import("sys")  # Importation du module sys
os = install_and_import("os")  # Importation du module os
logging = install_and_import("logging")  # Importation du module logging pour les logs internes
pd = install_and_import("pandas")  # Importation de pandas pour manipuler les données sous forme de DataFrame
sklearn_cluster = install_and_import("sklearn.cluster")  # Importation du module de clustering de sklearn
KMeans = sklearn_cluster.KMeans  # Extraction directe de la classe KMeans
sklearn_metrics = install_and_import("sklearn.metrics")  # Importation des métriques de sklearn
silhouette_score = sklearn_metrics.silhouette_score  # Fonction pour évaluer la qualité du clustering

from scripts.load_data import load_log_lines, extract_log_level  # Importation des fonctions de chargement de logs
from scripts.clean_data import clean_text  # Importation de la fonction de nettoyage de texte
from scripts.transform_data import transform_to_tfidf  # Importation de la fonction de vectorisation TF-IDF
from scripts.cluster import perform_kmeans_clustering, calculate_anomaly_scores  # Importation du clustering et score d’anomalie
from scripts.visualize import visualize_clusters  # Importation de la fonction de visualisation

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')  # Configuration du logger

def save_clusters(df_logs, filename='clustered_logs.csv'):  # Fonction pour sauvegarder les résultats de clustering dans un fichier CSV
    """
    Save the cluster assignments to a CSV file.
    """
    if os.path.exists(filename):  # Si le fichier existe déjà
        os.remove(filename)  # Supprime l'ancien fichier
        logging.info(f"Previous cluster file {filename} removed.")  # Message de confirmation
    df_logs.to_csv(filename, index=False)  # Sauvegarde la DataFrame au format CSV
    logging.info(f"Cluster assignments saved to '{filename}'.")  # Message de confirmation

def save_cluster_summary(df_logs, cluster_col='cluster', output_file='cluster_summary.csv'):  # Fonction pour sauvegarder un résumé des clusters
    """
    Compute and save summary statistics per cluster.
    """
    summary = df_logs.groupby(cluster_col).agg(  # Regroupe par cluster et compte les lignes
        count=(cluster_col, 'size')
    ).reset_index()

    summary.to_csv(output_file, index=False)  # Sauvegarde le résumé dans un fichier CSV
    logging.info(f"Cluster summary saved to '{output_file}'.")  # Message de confirmation
    logging.info(f"\n{summary}")  # Affiche le résumé

from sklearn.preprocessing import MinMaxScaler  # Importation du scaler pour normalisation
import numpy as np  # Importation de NumPy

def find_optimal_clusters(X, min_clusters=2, max_clusters=15):  # Fonction pour trouver le nombre optimal de clusters avec silhouette score
    """
    Find the optimal number of clusters using silhouette score.
    Tries cluster counts from min_clusters to max_clusters.
    """
    best_score = -1  # Score de silhouette initial
    best_k = min_clusters  # Nombre optimal de clusters initialisé
    for k in range(min_clusters, max_clusters + 1):  # Parcours de plusieurs valeurs de k
        kmeans = KMeans(n_clusters=k, random_state=42)  # Initialisation du modèle KMeans
        labels = kmeans.fit_predict(X)  # Prédiction des clusters
        score = silhouette_score(X, labels)  # Calcul du score de silhouette
        logging.info(f"Silhouette score for k={k}: {score:.4f}")  # Affiche le score pour k
        if score > best_score:  # Si ce score est meilleur que le précédent
            best_score = score  # Met à jour le meilleur score
            best_k = k  # Met à jour la meilleure valeur de k
    logging.info(f"Optimal number of clusters determined: {best_k}")  # Affiche le k optimal trouvé
    return best_k  # Retourne le nombre optimal de clusters

def normalize_anomaly_scores(df_logs):  # Fonction pour normaliser les scores d’anomalie entre 0 et 1
    """
    Normalize anomaly scores to range [0, 1].
    """
    scaler = MinMaxScaler()  # Initialisation du scaler
    df_logs['normalized_anomaly_score'] = scaler.fit_transform(df_logs[['anomaly_score']])  # Ajoute une colonne normalisée
    return df_logs  # Retourne la DataFrame mise à jour

def apply_anomaly_threshold(df_logs, threshold=0.7):  # Fonction pour marquer les anomalies dépassant un seuil
    """
    Flag logs as anomalies if normalized anomaly score exceeds threshold.
    """
    df_logs['is_anomaly'] = df_logs['normalized_anomaly_score'] > threshold  # Marque les anomalies selon le seuil
    return df_logs  # Retourne la DataFrame mise à jour

def main():  # Fonction principale
    # Get log file path from command line argument or use default
    if len(sys.argv) > 1:  # Si un chemin est passé en argument
        log_path = sys.argv[1]  # Utiliser ce chemin
    else:
        log_path = r"C:\Users\zakar\Desktop\GUI analyzer b comentsv2\GUI analyzer\log_analyser\Analyze_ML_kmeans\data\odoo.log"  # Chemin par défaut

    try:
        # Load log lines as individual data points
        log_lines = load_log_lines(log_path)  # Charge les lignes de log
    except FileNotFoundError as e:  # Si fichier introuvable
        logging.error(f"Error loading log data: {e}")  # Affiche l'erreur
        logging.error("No log data loaded. Please check the log file path and contents.")  # Message explicite
        return  # Sortie anticipée

    if not log_lines:  # Si aucune ligne chargée
        logging.error("No log data loaded. Please check the log file path and contents.")  # Message d’erreur
        return  # Sortie

    df_logs = pd.DataFrame({'raw_log': log_lines})  # Création d'une DataFrame avec les logs bruts

    df_logs['log_level'] = df_logs['raw_log'].apply(extract_log_level)  # Extraction du niveau de log pour chaque ligne

    df_logs['cleaned_message'] = df_logs['raw_log'].apply(clean_text)  # Nettoyage du contenu du message

    X_tfidf, tfidf_vectorizer = transform_to_tfidf(df_logs)  # Transformation en vecteurs TF-IDF

    n_clusters = find_optimal_clusters(X_tfidf)  # Détection automatique du nombre de clusters optimal

    df_logs, kmeans_model = perform_kmeans_clustering(df_logs, X_tfidf, n_clusters=n_clusters)  # Application du clustering KMeans

    df_logs = calculate_anomaly_scores(df_logs, X_tfidf, kmeans_model)  # Calcul des scores d’anomalie selon la distance au centre

    df_logs = normalize_anomaly_scores(df_logs)  # Normalisation des scores d’anomalie

    severity_weights = {  # Pondération selon la sévérité du niveau de log
        'CRITICAL': 3.0,
        'FATAL': 3.0,
        'ERROR': 2.0,
        'WARNING': 1.5,
        'INFO': 1.0,
        'DEBUG': 0.5
    }
    df_logs['severity_weight'] = df_logs['log_level'].map(severity_weights).fillna(1.0)  # Ajoute un poids selon le niveau
    df_logs['adjusted_anomaly_score'] = df_logs['normalized_anomaly_score'] * df_logs['severity_weight']  # Ajuste le score d’anomalie

    df_logs = apply_anomaly_threshold(df_logs, threshold=0.7)  # Applique un seuil pour identifier les anomalies

    logging.info("Cluster counts:")  # Affiche les comptes par cluster
    logging.info(f"\n{df_logs['cluster'].value_counts()}")

    logging.info("Anomaly counts:")  # Affiche le nombre d'anomalies détectées
    logging.info(f"\n{df_logs['is_anomaly'].value_counts()}")

    save_clusters(df_logs)  # Sauvegarde des résultats de clustering

    save_cluster_summary(df_logs)  # Sauvegarde du résumé de clustering

    anomalies_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anomalies.csv')  # Détermine le chemin du fichier d’anomalies
    df_logs[df_logs['is_anomaly']].to_csv(anomalies_file, index=False)  # Sauvegarde uniquement les anomalies
    logging.info(f"Anomalies saved to '{anomalies_file}'.")  # Message de confirmation

    visualize_clusters(df_logs, X_tfidf, kmeans_model, tfidf_vectorizer, anomaly_scores=df_logs['adjusted_anomaly_score'])  # Affiche les clusters en 3D avec score ajusté

if __name__ == "__main__":  # Vérifie que ce script est exécuté directement
    main()  # Lance la fonction principale
