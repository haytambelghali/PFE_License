import subprocess  # Pour exécuter des commandes système (ex: installation pip)
import sys  # Pour accéder aux arguments de la ligne de commande

# Fonction pour installer un package s'il n'est pas déjà installé, puis l'importer
def install_and_import(package):
    import importlib  # Pour importer dynamiquement un module
    try:
        return importlib.import_module(package)  # Tente d'importer le module
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])  # Installe le package via pip si absent
        return importlib.import_module(package)  # Réessaie d'importer

# Importation des modules nécessaires via la fonction d'installation/import dynamique
pd = install_and_import("pandas")  # pandas pour la gestion des DataFrames
plt = install_and_import("matplotlib.pyplot")  # matplotlib.pyplot pour les graphiques
sns = install_and_import("seaborn")  # seaborn pour des graphiques statistiques améliorés
PCA = install_and_import("sklearn.decomposition").PCA  # PCA pour réduction de dimensionnalité
np = install_and_import("numpy")  # numpy pour manipulations numériques
Normalize = install_and_import("matplotlib.colors").Normalize  # Normalisation des couleurs pour le graphique
LinearSegmentedColormap = install_and_import("matplotlib.colors").LinearSegmentedColormap  # Création de colormaps personnalisées
Axes3D = install_and_import("mpl_toolkits.mplot3d").Axes3D  # Support 3D pour matplotlib (import nécessaire même si non utilisé explicitement)

# Création d'une colormap allant du vert (faible anomalie) au rouge (forte anomalie)
red_green_cmap = LinearSegmentedColormap.from_list('GreenRed', ['green', 'yellow', 'red'])

# Fonction pour afficher un scatter plot 3D des clusters avec PCA
def plot_cluster_scatter_3d(df, X_tfidf, clusters, anomaly_scores=None):
    """
    Affiche un scatter 3D des clusters après réduction de dimension avec PCA.
    Si anomaly_scores est fourni, les points sont colorés selon le score d'anomalie.
    """
    reducer = PCA(n_components=3, random_state=42)  # PCA à 3 composantes principales
    X_reduced = reducer.fit_transform(X_tfidf)  # Transformation des données TF-IDF en 3D

    # Création d'un DataFrame pour le tracé
    df_plot = pd.DataFrame({
        'x': X_reduced[:, 0],
        'y': X_reduced[:, 1],
        'z': X_reduced[:, 2],
        'cluster': clusters.astype(str)  # Conversion des clusters en chaîne pour la gestion des couleurs
    })

    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')  # Création d'un axe 3D

    if anomaly_scores is not None:
        df_plot['anomaly_score'] = anomaly_scores
        # Normalisation des scores d'anomalie entre le 5e et 95e percentile pour la colorisation
        norm = Normalize(vmin=np.percentile(anomaly_scores, 5), vmax=np.percentile(anomaly_scores, 95))
        # Scatter plot coloré selon le score d'anomalie avec la colormap verte à rouge
        sc = ax.scatter(df_plot['x'], df_plot['y'], df_plot['z'], c=df_plot['anomaly_score'],
                        cmap=red_green_cmap, s=60, alpha=0.8, norm=norm)
        cbar = fig.colorbar(sc, ax=ax, shrink=0.5, aspect=10)  # Barre de couleur
        cbar.set_label('Anomaly Score')  # Label de la barre de couleur
        ax.set_title('3D Cluster visualization with Anomaly Score (PCA)')
    else:
        # Scatter plot simple coloré selon le numéro de cluster avec une palette tab10
        scatter = ax.scatter(df_plot['x'], df_plot['y'], df_plot['z'], c=clusters.astype(int),
                             cmap='tab10', s=60, alpha=0.7)
        ax.set_title('3D Cluster visualization (PCA)')

    # Étiquettes des axes
    ax.set_xlabel('Component 1')
    ax.set_ylabel('Component 2')
    ax.set_zlabel('Component 3')

    plt.tight_layout()

    # Si l’argument --save-images est fourni, enregistrer le graphique au lieu de l’afficher
    if "--save-images" in sys.argv:
        import os
        save_folder = sys.argv[sys.argv.index("--save-images") + 1]  # Récupère le chemin du dossier
        filename = os.path.join(save_folder, "Analyze_ML_kmeans_scatter.png")  # Nom du fichier image
        plt.savefig(filename)  # Sauvegarde l’image
        print(f"Saved image to {filename}")
    else:
        plt.show()  # Sinon affiche le graphique

# Fonction pour afficher un histogramme des tailles des clusters
def plot_cluster_sizes(df):
    """
    Affiche un diagramme en barres des tailles des clusters.
    """
    cluster_counts = df['cluster'].value_counts().sort_index()  # Compte des logs par cluster, trié par index
    plt.figure(figsize=(8, 6))
    sns.barplot(x=cluster_counts.index.astype(str), y=cluster_counts.values, palette='tab10')  # Barplot avec palette tab10

    # Enregistrement optionnel si --save-images présent
    if "--save-images" in sys.argv:
        import os
        save_folder = sys.argv[sys.argv.index("--save-images") + 1]
        filename = os.path.join(save_folder, "Analyze_ML_kmeans_cluster_sizes.png")
        plt.savefig(filename)
        print(f"Saved image to {filename}")
    else:
        plt.show()

# Fonction pour afficher un histogramme des logs par tranche de score d’anomalie
def plot_anomaly_score_ranges(df, bins=[0, 0.1, 0.2, 0.3, 1.0]):
    """
    Affiche un diagramme en barres des nombres de logs dans des intervalles de scores d’anomalie.
    """
    df['anomaly_range'] = pd.cut(df['normalized_anomaly_score'], bins=bins, right=False)  # Classement par tranche
    range_counts = df['anomaly_range'].value_counts().sort_index()  # Compte par tranche, trié
    plt.figure(figsize=(8, 6))
    sns.barplot(x=range_counts.index.astype(str), y=range_counts.values, palette='viridis')  # Barplot avec palette viridis
    plt.title('Log Counts by Anomaly Score Range')
    plt.xlabel('Anomaly Score Range')
    plt.ylabel('Count')

    # Enregistrement optionnel si --save-images présent
    if "--save-images" in sys.argv:
        import os
        save_folder = sys.argv[sys.argv.index("--save-images") + 1]
        filename = os.path.join(save_folder, "Analyze_ML_kmeans_anomaly_score_ranges.png")
        plt.savefig(filename)
        print(f"Saved image to {filename}")
    else:
        plt.show()

# Affiche les termes les plus représentatifs par cluster
def print_top_terms_per_cluster(kmeans_model, tfidf_vectorizer, top_n=10):
    order_centroids = kmeans_model.cluster_centers_.argsort()[:, ::-1]  # Indices des termes triés par poids décroissant
    terms = tfidf_vectorizer.get_feature_names_out()  # Liste des termes du vectoriseur TF-IDF
    for i in range(kmeans_model.n_clusters):
        top_terms = [terms[ind] for ind in order_centroids[i, :top_n]]  # Top N termes par cluster
        print(f"Cluster {i}: {', '.join(top_terms)}")  # Affiche la liste des termes

# Fonction principale de visualisation : scatter 3D + impression des termes par cluster
def visualize_clusters(df_logs, X_tfidf, kmeans_model, tfidf_vectorizer=None, top_n_terms=10, anomaly_scores=None):
    clusters = df_logs['cluster'].values  # Récupère les clusters
    if anomaly_scores is None:
        anomaly_scores = None
        if 'anomaly_score' in df_logs.columns:
            anomaly_scores = df_logs['anomaly_score'].values  # Récupère les scores d’anomalie si présents
    plot_cluster_scatter_3d(df_logs, X_tfidf, clusters, anomaly_scores=anomaly_scores)  # Affiche le scatter 3D
    # Suppression de l’appel à plot_cluster_sizes selon la demande de l’utilisateur
    if tfidf_vectorizer is not None:
        print("\nTop terms per cluster:")
        print_top_terms_per_cluster(kmeans_model, tfidf_vectorizer, top_n_terms)  # Affiche les termes clés par cluster
