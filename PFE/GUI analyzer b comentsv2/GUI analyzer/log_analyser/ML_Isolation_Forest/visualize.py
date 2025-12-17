import matplotlib.pyplot as plt
import pandas as pd

def plot_anomaly_distribution(df):
    import matplotlib.pyplot as plt
    import pandas as pd

    # Calcul du nombre d'anomalies par heure
    anomaly_by_hour = df[df['anomaly'] == -1].groupby('hour').size()
    # Assurer que toutes les heures sont présentes dans l'index
    all_hours = pd.Series(0, index=range(24))
    anomaly_by_hour = all_hours.add(anomaly_by_hour, fill_value=0)

    # Préparation du texte explicatif
    summary = ""
    summary += f"Nombre d'anomalies par heure:\n{anomaly_by_hour.to_string()}\n\n"
    summary += "Explication:\n- Le graphique en barres montre la distribution des anomalies détectées par heure.\n"
    summary += "- Des barres plus hautes indiquent plus d'anomalies détectées à cette heure.\n"
    summary += "- Cela aide à identifier les périodes d'activité inhabituelle.\n"

    return anomaly_by_hour, summary

def plot_combined_visualizations(df_anomalies, X_train, y_train, X_test, y_test):
    import matplotlib.pyplot as plt
    import numpy as np

    anomaly_by_hour, summary = plot_anomaly_distribution(df_anomalies)

    fig = plt.figure(figsize=(12, 12))

    # Premier subplot : nombre d'anomalies par heure
    ax1 = fig.add_subplot(2, 1, 1)
    anomaly_by_hour.plot(kind='bar', color='red', ax=ax1)
    ax1.set_title('Nombre d\'anomalies par heure')
    ax1.set_xlabel('Heure de la journée')
    ax1.set_ylabel('Nombre d\'anomalies')

    # Deuxième subplot : distribution des scores d'anomalie
    ax2 = fig.add_subplot(2, 1, 2)
    ax2.hist(df_anomalies['anomaly_score'], bins=50, color='purple', alpha=0.7)
    ax2.set_title('Distribution des scores d\'anomalie')
    ax2.set_xlabel('Score d\'anomalie')
    ax2.set_ylabel('Fréquence')

    plt.tight_layout()
    plt.show()  # Non-blocking display

    return summary

def plot_isolation_forest_results(X_train, y_train, X_test, y_test):
    import matplotlib.pyplot as plt
    import numpy as np
    from sklearn.decomposition import PCA

    # Combinaison des données d'entraînement et de test
    X_combined = np.vstack((X_train, X_test))
    y_combined = np.hstack((y_train, y_test))

    # Application de PCA pour réduire à 2 dimensions
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(X_combined)

    fig, ax = plt.subplots(figsize=(8, 6))

    # Attribution des couleurs selon les labels (vert = normal, rouge = anomalie)
    colors = np.array(['green' if label == 1 else 'red' for label in y_combined])
    scatter = ax.scatter(X_pca[:, 0], X_pca[:, 1], c=colors, label='Points de données')

    ax.set_title('Résultats de l\'Isolation Forest (réduction PCA)')
    ax.set_xlabel('Composante principale 1')
    ax.set_ylabel('Composante principale 2')

    # Création de la légende
    handles = [plt.Line2D([0], [0], marker='o', color='w', label='Normal', markerfacecolor='green', markersize=8),
               plt.Line2D([0], [0], marker='o', color='w', label='Anomalie', markerfacecolor='red', markersize=8)]
    ax.legend(handles=handles, loc='upper right')

    plt.tight_layout()
    plt.show()  # Non-blocking display

# Alternative: Add this at the end of your script to keep all windows open
# plt.show()  # This will block until all windows are closed