import subprocess  # Pour exécuter des commandes système (installation pip)
import sys  # Pour accéder à l’interpréteur Python actuel

# Fonction pour installer un package s'il n'est pas déjà installé, puis l'importer
def install_and_import(package):
    import importlib  # Pour importer dynamiquement un module
    try:
        return importlib.import_module(package)  # Tente d’importer le module
    except ImportError:
        # Si échec, installe le package via pip
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return importlib.import_module(package)  # Puis importe à nouveau

# Importation de la classe TfidfVectorizer via la fonction d'installation/import
TfidfVectorizer = install_and_import("sklearn.feature_extraction.text").TfidfVectorizer

# Fonction pour transformer les messages nettoyés en vecteurs TF-IDF
def transform_to_tfidf(df):
    tfidf_vectorizer = TfidfVectorizer(max_features=5000)  # Création du vectoriseur TF-IDF avec max 5000 features
    X_tfidf = tfidf_vectorizer.fit_transform(df['cleaned_message'])  # Apprentissage et transformation des textes en vecteurs
    return X_tfidf, tfidf_vectorizer  # Retourne la matrice TF-IDF et le vectoriseur entraîné
