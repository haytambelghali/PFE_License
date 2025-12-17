import subprocess  # Permet d'exécuter des sous-processus (comme pip install)
import sys  # Fournit l'accès à certaines variables et fonctions du système
import re  # Bibliothèque pour les expressions régulières
import os  # Module pour interagir avec le système de fichiers
import pandas as pd  # Importation de la bibliothèque pandas pour manipuler des DataFrames
import numpy as np  # Importation de NumPy pour les calculs numériques
from collections import Counter  # Permet de compter les éléments d'une séquence
from sklearn.preprocessing import LabelEncoder, Normalizer, OneHotEncoder  # Outils de prétraitement pour les données
from sklearn.feature_extraction.text import TfidfVectorizer  # Transforme du texte en vecteurs numériques avec TF-IDF
from sklearn.pipeline import FeatureUnion, Pipeline  # Pour construire des pipelines de transformation
from sklearn.compose import ColumnTransformer  # Pour appliquer différentes transformations à différentes colonnes
from sklearn.decomposition import PCA  # Réduction de dimensionnalité par analyse en composantes principales
from scipy.sparse import hstack, csr_matrix  # Manipulation de matrices creuses

def install_and_import(package):  # Fonction pour installer un package s'il n'est pas déjà présent
    import importlib  # Module pour importer dynamiquement un module
    try:
        return importlib.import_module(package)  # Essaye d'importer le module
    except ImportError:
        import subprocess  # Réimporte subprocess au cas où
        import sys  # Réimporte sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])  # Installe le package via pip
        return importlib.import_module(package)  # Réessaye d'importer après installation

plotly = install_and_import("plotly")  # Installe et importe le module plotly si nécessaire
import plotly.express as px  # Importation de plotly.express pour les graphiques interactifs
import plotly.graph_objects as go  # Importation des objets de traçage personnalisés de plotly

from sklearn.metrics import pairwise_distances_argmin_min  # Permet de calculer la distance minimale entre les points

def install_and_import(package):  # Redéfinition de la fonction d'installation (même que plus haut)
    import importlib
    try:
        return importlib.import_module(package)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return importlib.import_module(package)
    
def parse_logs(filepaths):  # Fonction pour analyser les fichiers logs et extraire des données structurées
    """
    Parse multiple log files and extract structured data.
    Supports the odoo.log format.
    """
    pattern1 = re.compile(  # Premier motif regex pour extraire les informations des lignes de log
        r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) "
        r"(?P<pid>\d+) "
        r"(?P<level>[A-Z]+) "
        r"(?P<user>\w+) "
        r"(?P<module>[\w\.]+): "
        r"(?P<message>.+)"
    )
    pattern2 = re.compile(  # Deuxième motif regex alternatif pour gérer d'autres formats
        r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) "
        r"(?P<pid>\d+) "
        r"(?P<level>[A-Z]+) "
        r"(?P<user>\S+) "
        r"(?P<module>[\w\.]+): "
        r"(?P<message>.+)"
    )
    parsed_logs = []  # Liste pour stocker les logs extraits
    for filepath in filepaths:  # Parcours des chemins de fichiers donnés
        if not os.path.isfile(filepath):  # Vérifie si le fichier existe
            print(f"Warning: Log file {filepath} not found, skipping.")  # Avertit si le fichier n'existe pas
            continue  # Passe au fichier suivant
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:  # Ouvre le fichier en lecture
            for line in f:  # Parcourt chaque ligne du fichier
                match = pattern1.match(line)  # Tente de faire correspondre la ligne avec le premier motif regex
                if not match:
                    match = pattern2.match(line)  # Tente avec le deuxième motif si le premier échoue
                if match:
                    parsed_logs.append(match.groupdict())  # Ajoute le dictionnaire des groupes extraits
    df = pd.DataFrame(parsed_logs)  # Convertit les logs en DataFrame pandas

    # Data validation and normalization
    if not df.empty:
        # Standardize 'user' column: replace '?' or empty with 'unknown'
        df['user'] = df['user'].replace({'?': 'unknown', '': 'unknown'})

        # Ensure 'level' column is uppercase and valid
        valid_levels = {"INFO", "WARNING", "ERROR", "CRITICAL", "ALERT", "ALARM", "DEBUG", "NOTICE"}
        df['level'] = df['level'].str.upper()
        df.loc[~df['level'].isin(valid_levels), 'level'] = 'OTHER'

    return df  # Retourne les logs sous forme de DataFrame pandas

def feature_engineering(df):  # Fonction de génération de caractéristiques (features) à partir des logs
    """
    Perform feature engineering on the parsed logs DataFrame.
    Vectorize each entire log line as a single text data point using TfidfVectorizer.
    """
    combined_text = df.astype(str).agg(' '.join, axis=1)  # Combine toutes les colonnes d'une ligne en une seule chaîne

    tfidf = TfidfVectorizer(max_features=100)  # Crée un vecteur TF-IDF limité à 100 caractéristiques
    X = tfidf.fit_transform(combined_text)  # Applique la vectorisation TF-IDF sur les textes combinés

    normalizer = Normalizer()  # Initialise un normaliseur pour normaliser les vecteurs
    X_normalized = normalizer.fit_transform(X)  # Applique la normalisation

    return X_normalized, None, None, tfidf  # Retourne les données normalisées et le vectoriseur TF-IDF

def perform_clustering(X, df, n_clusters=4):  # Fonction de regroupement (clustering) des logs selon leur niveau
    """
    Removed KMeans clustering. Assign clusters based on log levels.
    """
    level_to_cluster = {  # Dictionnaire qui associe chaque niveau de log à un numéro de cluster
        "INFO": 0,
        "WARNING": 1,
        "ERROR": 2,
        "CRITICAL": 3,
        "ALERT": 4,
        "ALARM": 4,
        "DEBUG": 5,
        "NOTICE": 6  # NOTICE est ajouté comme niveau optionnel
    }
    clusters = df['level'].map(level_to_cluster).fillna(6).astype(int)  # Associe chaque ligne à un cluster selon son niveau
    return None, clusters  # Retourne les clusters (pas de modèle KMeans ici)

def calculate_anomaly_scores(X, kmeans):  # Fonction pour calculer des scores d’anomalie (non utilisée ici)
    """
    Removed anomaly scoring as clustering is based on log levels.
    """
    return np.zeros(X.shape[0])  # Retourne un tableau de zéros (pas de calcul réel d’anomalie)

def assign_cluster_names(df, clusters, n_clusters):  # Fonction pour attribuer des noms aux clusters
    """
    Assign cluster names based on fixed log level clusters.
    """
    cluster_names = {  # Dictionnaire associant des noms à chaque cluster
        0: "INFO",
        1: "WARNING",
        2: "ERROR",
        3: "CRITICAL",
        4: "ALERT/ALARM",
        5: "DEBUG",
        6: "OTHER"
    }
    return cluster_names  # Retourne le dictionnaire des noms de cluster

def print_cluster_summary(df, clusters, anomaly_scores, cluster_names, n_clusters):  # Fonction pour afficher un résumé des clusters
    """
    Print summary statistics and cluster names based on log level clusters.
    """
    df['cluster'] = clusters  # Ajoute les numéros de clusters à la DataFrame
    df['anomaly_score'] = anomaly_scores  # Ajoute les scores d'anomalie à la DataFrame

    print("Cluster sizes:")  # Affiche la taille de chaque cluster
    print(df['cluster'].value_counts())  # Compte le nombre d'éléments dans chaque cluster

    print("\nCluster names:")  # Affiche le nom associé à chaque cluster
    for i in range(n_clusters):
        print(f"{i}: {cluster_names.get(i, 'Unknown')}")  # Affiche le nom du cluster, ou 'Unknown' si non défini

    print("\nTop log levels per cluster:")  # Affiche les niveaux de logs les plus fréquents par cluster
    for i in range(n_clusters):
        cluster_levels = df[df['cluster'] == i]['level']  # Filtre les niveaux de log du cluster courant
        print(f"Cluster {i}:")
        print(cluster_levels.value_counts().head())  # Affiche les 5 niveaux les plus fréquents

    print("\nTop users per cluster:")  # Affiche les utilisateurs les plus fréquents par cluster
    for i in range(n_clusters):
        cluster_users = df[df['cluster'] == i]['user']  # Filtre les utilisateurs du cluster courant
        print(f"Cluster {i}:")
        print(cluster_users.value_counts().head())  # Affiche les 5 utilisateurs les plus fréquents

    print("\nSample messages with clusters:")  # Affiche quelques exemples de messages avec leurs clusters
    print(df[['message', 'cluster']].head())  # Affiche les premières lignes avec message et cluster

def reduce_dimensions(X):  # Fonction de réduction de dimensionnalité à 2D pour visualisation
    """
    Reduce feature matrix X to 2D using PCA for visualization.
    """
    pca = PCA(n_components=2)  # Initialise une PCA avec 2 composantes principales
    X_2d = pca.fit_transform(X.toarray() if hasattr(X, "toarray") else X)  # Applique la PCA (convertit en dense si nécessaire)
    return X_2d  # Retourne les données projetées en 2D

from sklearn.neighbors import NearestNeighbors  # Import pour rechercher les plus proches voisins

def plot_clusters(X_2d, clusters, cluster_names, n_clusters, df_logs):  # Fonction pour tracer les clusters avec Plotly
    """
    Plot clusters in 2D space with Plotly, showing cluster names and colors based on log levels.
    Adds lines between nearest neighbors to show resemblance.
    Displays event message on hover.
    """
    cluster_colors = {  # Définition des couleurs associées à chaque cluster
        0: 'dodgerblue',      # INFO
        1: 'orange',          # WARNING
        2: 'red',             # ERROR
        3: 'purple',          # CRITICAL
        4: 'brown',           # ALERT/ALARM
        5: 'green',           # DEBUG
        6: 'gray'             # OTHER
    }
    colors = [cluster_colors.get(c, 'gray') for c in clusters]  # Associe une couleur à chaque cluster

    nbrs = NearestNeighbors(n_neighbors=3, algorithm='ball_tree').fit(X_2d)  # Recherche des plus proches voisins
    distances, indices = nbrs.kneighbors(X_2d)  # Calcule les voisins pour chaque point

    fig = go.Figure()  # Initialise la figure Plotly

    for i, neighbors in enumerate(indices):  # Trace des lignes entre chaque point et ses voisins
        for neighbor in neighbors[1:]:  # Ignore le point lui-même
            fig.add_trace(go.Scatter(
                x=[X_2d[i, 0], X_2d[neighbor, 0]],
                y=[X_2d[i, 1], X_2d[neighbor, 1]],
                mode='lines',
                line=dict(color='black', width=0.5),
                hoverinfo='none',
                showlegend=False
            ))

    hover_texts = df_logs['message'].tolist()  # Prépare les textes à afficher au survol
    fig.add_trace(go.Scatter(
        x=X_2d[:, 0],
        y=X_2d[:, 1],
        mode='markers',
        marker=dict(color=colors, size=8),
        text=hover_texts,
        hoverinfo='text',
        name='Log Events'
    ))

    for idx, color in cluster_colors.items():  # Ajoute manuellement les légendes pour chaque couleur/cluster
        fig.add_trace(go.Scatter(
            x=[None],
            y=[None],
            mode='markers',
            marker=dict(size=10, color=color),
            legendgroup=cluster_names.get(idx, f"Cluster {idx}"),
            showlegend=True,
            name=cluster_names.get(idx, f"Cluster {idx}")
        ))

    fig.update_layout(  # Met à jour les options de la figure
        title="Log Events Colored by Log Level Clusters with Resemblance Lines",
        xaxis_title="Principal Component 1",
        yaxis_title="Principal Component 2",
        legend_title="Log Level Clusters",
        hovermode='closest'
    )

    fig.show()  # Affiche la figure

def main():  # Fonction principale du programme
    if len(sys.argv) > 1:  # Vérifie qu’au moins un chemin de fichier a été donné
        log_files = sys.argv[1:]  # Récupère la liste des fichiers logs depuis les arguments
    else:
        print("Error: Please provide at least one log file path as argument.")  # Affiche une erreur si aucun fichier
        sys.exit(1)  # Termine le programme avec une erreur

    df_logs = parse_logs(log_files)  # Analyse les fichiers logs
    if df_logs.empty:  # Vérifie que des logs ont été extraits
        print("No logs parsed. Exiting.")  # Affiche un message si aucun log trouvé
        sys.exit(1)  # Termine le programme

    X_normalized, level_encoder, module_encoder, tfidf = feature_engineering(df_logs)  # Applique le prétraitement
    _, clusters = perform_clustering(X_normalized, df_logs)  # Calcule les clusters (selon les niveaux de log)
    anomaly_scores = calculate_anomaly_scores(X_normalized, None)  # Calcule les scores d’anomalie (fictifs ici)
    cluster_names = assign_cluster_names(df_logs, clusters, n_clusters=7)  # Attribue des noms aux clusters
    print_cluster_summary(df_logs, clusters, anomaly_scores, cluster_names, n_clusters=7)  # Affiche un résumé
    X_2d = reduce_dimensions(X_normalized)  # Réduction de dimensionnalité pour affichage
    plot_clusters(X_2d, clusters, cluster_names, n_clusters=7, df_logs=df_logs)  # Affiche les clusters

if __name__ == "__main__":  # Si ce fichier est exécuté directement
    main()  # Appelle la fonction principale
