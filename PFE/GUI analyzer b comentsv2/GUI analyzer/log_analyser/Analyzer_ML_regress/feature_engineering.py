import subprocess  # Importe le module subprocess pour exécuter des commandes systèmes
import sys  # Importe le module sys pour accéder à des variables spécifiques du système

def install_and_import(package):  # Définit une fonction pour installer puis importer un package
    import importlib  # Importe importlib pour effectuer des imports dynamiques
    try:
        return importlib.import_module(package)  # Essaie d'importer le module demandé
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])  # Installe le package via pip
        return importlib.import_module(package)  # Puis l'importe à nouveau après installation

pd = install_and_import("pandas")  # Installe et importe pandas
OneHotEncoder = install_and_import("sklearn.preprocessing").OneHotEncoder  # Installe sklearn.preprocessing et récupère OneHotEncoder
from collections import Counter  # Importe Counter pour compter les occurrences
np = install_and_import("numpy")  # Installe et importe numpy

def feature_engineering(df):  # Définit la fonction principale de feature engineering
    """
    Transform the log DataFrame into features for modeling:
    - Encode HTTP methods as counts
    - Encode modules by frequency sum
    - Encode user activity counts
    - Encode log levels counts
    - Extract message pattern frequencies
    - Add time-based features (hour of day, day of week)
    - Normalize numeric features
    - Impute missing values
    - Drop non-numeric columns not useful for modeling
    """
    all_methods = set(m for methods in df['http_methods'] for m in methods)  # Construit l'ensemble des méthodes HTTP distinctes
    for method in all_methods:
        df[f'http_method_{method}'] = df['http_methods'].apply(lambda methods: methods.count(method))  # Compte le nombre d'occurrences de chaque méthode

    all_modules = [mod for mods in df['modules'] for mod in mods]  # Aplatie la liste des modules
    module_freq = Counter(all_modules)  # Compte la fréquence de chaque module
    df['module_freq_sum'] = df['modules'].apply(lambda mods: sum(module_freq[m] for m in mods))  # Somme des fréquences des modules par ligne

    # User activity counts
    all_users = [user for users in df['users'] for user in users]  # Aplatie la liste des utilisateurs
    user_freq = Counter(all_users)  # Compte la fréquence de chaque utilisateur
    df['user_activity_sum'] = df['users'].apply(lambda users: sum(user_freq[u] for u in users))  # Ajoute la somme des fréquences des utilisateurs par ligne

    # Log levels counts
    all_levels = [level for levels in df['levels'] for level in levels]  # Aplatie la liste des niveaux de log
    level_freq = Counter(all_levels)  # Compte la fréquence de chaque niveau de log
    df['log_level_sum'] = df['levels'].apply(lambda levels: sum(level_freq[l] for l in levels))  # Ajoute la somme des fréquences des niveaux de log par ligne

    # Message pattern frequencies (simple example: count of unique messages)
    df['unique_message_count'] = df['messages'].apply(lambda msgs: len(set(msgs)))  # Compte le nombre de messages uniques par ligne

    # Time-based features
    df['hour_of_day'] = pd.to_datetime(df['window_start']).dt.hour  # Extrait l'heure de la colonne window_start
    df['day_of_week'] = pd.to_datetime(df['window_start']).dt.dayofweek  # Extrait le jour de la semaine de la colonne window_start

    # Normalize numeric features
    numeric_cols = ['avg_cpu', 'avg_mem', 'module_freq_sum', 'user_activity_sum', 'log_level_sum', 'unique_message_count', 'hour_of_day', 'day_of_week']  # Colonnes à normaliser
    for col in numeric_cols:
        mean = df[col].mean()  # Calcule la moyenne de la colonne
        std = df[col].std()  # Calcule l'écart-type de la colonne
        df[col] = (df[col] - mean) / std  # Normalise la colonne en (valeur-moyenne)/écart-type

    # Impute missing values with conversion to numeric to avoid FutureWarning
    df['avg_cpu'] = pd.to_numeric(df['avg_cpu'], errors='coerce').fillna(0)  # Convertit avg_cpu en valeur numérique, remplace NaN par 0
    df['avg_mem'] = pd.to_numeric(df['avg_mem'], errors='coerce').fillna(0)  # Convertit avg_mem en valeur numérique, remplace NaN par 0

    # Drop original columns not needed for modeling
    df_model = df.drop(columns=['modules', 'users', 'levels', 'messages', 'http_methods', 'window_start'])  # Supprime les colonnes initiales inutiles

    return df_model  # Retourne le DataFrame final prêt pour le modèle
