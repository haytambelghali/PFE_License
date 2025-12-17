


import subprocess  # Pour exécuter des commandes système (ici pour installer des packages)
import sys  # Pour accéder aux arguments et informations du système Python

# Fonction pour installer et importer dynamiquement un module Python
def install_and_import(package):
    import importlib  # Pour importer dynamiquement des modules
    try:
        return importlib.import_module(package)  # Essaye d'importer le module
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])  # Si échec, installe le module
        return importlib.import_module(package)  # Puis importe à nouveau

IsolationForest = install_and_import("sklearn.ensemble").IsolationForest  # Importe la classe IsolationForest de sklearn.ensemble
pd = install_and_import("pandas")  # Importe le module pandas
joblib = install_and_import("joblib")  # Importe joblib pour sauvegarder/charger des modèles

# Fonction pour sauvegarder le modèle Isolation Forest dans un fichier
def save_model(model, filename='model_isolation_forest.pkl'):
    joblib.dump(model, filename)  # Sauvegarde du modèle dans un fichier .pkl

# Fonction pour charger un modèle existant depuis un fichier
def load_model(filename='model_isolation_forest.pkl'):
    try:
        model = joblib.load(filename)  # Tente de charger le modèle
        print("Modèle chargé avec succès.")  # Message de succès
        return model  # Retourne le modèle chargé
    except FileNotFoundError:  # Si le fichier n’existe pas
        print("Aucun modèle trouvé. Entraînement d'un nouveau modèle.")  # Message d'information
        return None  # Retourne None pour entraîner un nouveau modèle

# Fonction pour entraîner un modèle Isolation Forest et détecter les anomalies
def train_isolation_forest(X_tfidf, contamination=0.05, model=None):
    # Créer le modèle Isolation Forest si aucun n’est fourni
    if model is None:
        model = IsolationForest(contamination=contamination, random_state=42)  # Instanciation du modèle avec paramètre de contamination

    model.fit(X_tfidf)  # Entraîne le modèle sur les vecteurs TF-IDF

    predictions = model.predict(X_tfidf)  # Prédit les anomalies : -1 pour anomalie, 1 pour normal

    anomaly_scores = model.decision_function(X_tfidf)  # Calcule les scores d’anomalie (plus bas = plus suspect)

    return model, predictions, anomaly_scores  # Retourne le modèle entraîné, les prédictions et les scores

# Fonction principale pour détecter les anomalies à partir des données de log vectorisées
def detect_anomalies(df_logs, X_tfidf, model=None):
    model, predictions, anomaly_scores = train_isolation_forest(X_tfidf, model=model)  # Entraîne ou utilise le modèle pour détecter

    df_logs['anomaly'] = predictions  # Ajoute une colonne indiquant si c’est une anomalie ou non

    df_logs['anomaly_score'] = anomaly_scores  # Ajoute une colonne avec le score d’anomalie

    anomalies = df_logs[df_logs['anomaly'] == -1]  # Extrait uniquement les lignes considérées comme anomalies

    save_model(model)  # Sauvegarde le modèle pour réutilisation future

    return df_logs, anomalies  # Retourne la DataFrame enrichie et les anomalies seules
