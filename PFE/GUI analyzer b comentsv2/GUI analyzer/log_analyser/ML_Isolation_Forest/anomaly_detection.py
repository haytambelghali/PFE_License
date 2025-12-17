import pandas as pd  # Importation de pandas pour la manipulation des tableaux de données
from sklearn.ensemble import IsolationForest  # Importation du modèle IsolationForest de scikit-learn

def detect_anomalies(df_features, contamination=0.05):  # Définition de la fonction de détection d'anomalies
    from sklearn.ensemble import IsolationForest  # Importation du modèle IsolationForest (répétition locale, utile si appelée isolément)
    import numpy as np  # Importation de numpy pour le calcul de statistiques
    
    # Initialize Isolation Forest model with tuned parameters
    model = IsolationForest(contamination=contamination, random_state=42, n_estimators=200, max_samples='auto', max_features=1.0)  # Initialisation du modèle Isolation Forest avec des paramètres spécifiques
    
    # Fit the model
    model.fit(df_features)  # Entraînement du modèle Isolation Forest sur les features
    
    # Predict anomalies
    preds = model.predict(df_features)  # Prédit si chaque ligne est normale (1) ou anormale (-1)

    # Calculate anomaly scores
    scores = model.decision_function(df_features)  # Calcule le score d’anomalie pour chaque ligne

    # Create a copy of df_features to avoid modifying the input dataframe
    df_result = df_features.copy()  # Copie du DataFrame original pour ne pas le modifier directement
    df_result['anomaly'] = preds  # Ajout de la colonne 'anomaly' avec la prédiction du modèle
    df_result['anomaly_score'] = scores  # Ajout de la colonne 'anomaly_score' avec les scores du modèle

    # Add anomaly flag for scores below threshold (e.g., 5th percentile)
    threshold_score = np.percentile(scores, 5)  # Définition du seuil des anomalies comme le 5ème percentile des scores
    df_result['anomaly_flag'] = df_result['anomaly_score'] < threshold_score  # Ajout d'un booléen 'anomaly_flag' si le score est inférieur au seuil

    # Preserve the 'hour' column if present in the original DataFrame
    if 'hour' in df_features.columns:
        df_result['hour'] = df_features['hour']

    return df_result  # Retourne le DataFrame final avec les anomalies marquées
