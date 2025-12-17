from scripts.install_utils import install_and_import  # Importation de la fonction d'installation/importation dynamique

sklearn_cluster = install_and_import("sklearn.cluster")  # Importation du module de clustering de scikit-learn
MiniBatchKMeans = sklearn_cluster.MiniBatchKMeans  # Extraction de la classe MiniBatchKMeans
pd = install_and_import("pandas")  # Importation de pandas pour manipuler les DataFrames
sklearn_metrics = install_and_import("sklearn.metrics")  # Importation du module de métriques de scikit-learn
pairwise_distances_argmin_min = sklearn_metrics.pairwise_distances_argmin_min  # Fonction pour calculer la distance minimale aux centres de clusters

# Fonction pour appliquer le clustering MiniBatchKMeans sur les données vectorisées
def perform_kmeans_clustering(df_logs, X_tfidf, n_clusters=5):
    """
    Perform MiniBatchKMeans clustering and assign cluster labels.
    """
    kmeans = MiniBatchKMeans(n_clusters=n_clusters, random_state=42, batch_size=1000)  # Création du modèle MiniBatchKMeans
    clusters = kmeans.fit_predict(X_tfidf)  # Entraîne le modèle et prédit les clusters
    df_logs['cluster'] = clusters  # Ajoute une colonne de labels de cluster dans le DataFrame
    return df_logs, kmeans  # Retourne le DataFrame mis à jour et le modèle entraîné

# Fonction pour calculer les scores d’anomalie à partir des distances aux centres de clusters
def calculate_anomaly_scores(df_logs, X_tfidf, kmeans):
    """
    Calculate anomaly scores as distance to nearest cluster center.
    Higher distance means higher anomaly.
    """
    _, distances = pairwise_distances_argmin_min(X_tfidf, kmeans.cluster_centers_)  # Calcule la distance au centre le plus proche
    df_logs['anomaly_score'] = distances  # Enregistre les distances comme scores d’anomalie
    return df_logs  # Retourne le DataFrame enrichi avec les scores
