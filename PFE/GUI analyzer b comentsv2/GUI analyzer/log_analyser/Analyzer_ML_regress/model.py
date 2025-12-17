import subprocess  # Pour exécuter des commandes système comme l’installation de paquets
import sys  # Pour accéder aux arguments de la ligne de commande et au chemin d’exécution

def install_and_import(package):  # Fonction qui tente d’importer un package, sinon l’installe puis l’importe
    import importlib  # Utilisé pour importer dynamiquement des modules
    try:
        return importlib.import_module(package)  # Tente d’importer le module
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])  # Si erreur, installe le package via pip
        return importlib.import_module(package)  # Puis importe le module après installation

pd = install_and_import("pandas")  # Installe et importe pandas
train_test_split = install_and_import("sklearn.model_selection").train_test_split  # Importe la fonction de split des données
LinearRegression = install_and_import("sklearn.linear_model").LinearRegression  # Importe le modèle de régression linéaire (pas utilisé ici)
r2_score = install_and_import("sklearn.metrics").r2_score  # Importe la métrique R² pour évaluer la performance du modèle
plt = install_and_import("matplotlib.pyplot")  # Importe matplotlib pour l'affichage graphique

def train_and_evaluate(df, target_column='error_count'):  # Fonction d'entraînement et d'évaluation du modèle
    """
    Train and evaluate a regression model to predict error counts in log data.

    Args:
        df (pd.DataFrame): DataFrame contenant les caractéristiques et la cible
        target_column (str): Nom de la colonne cible (par défaut : 'error_count')

    Returns:
        model: Le modèle de régression entraîné
    """
    import sys
    from sklearn.linear_model import LinearRegression  # Import LinearRegression model
    from sklearn.model_selection import train_test_split  # For train/test split
    from sklearn.metrics import r2_score, mean_squared_error  # For evaluation metrics
    import numpy as np  # For numerical operations
    import matplotlib.pyplot as plt  # Import matplotlib for plotting

    X = df.drop(columns=[target_column])  # Separate features by dropping target column
    y = df[target_column]  # Get target column

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)  # Split data into train/test

    # Define and train LinearRegression model
    lr = LinearRegression()
    lr.fit(X_train, y_train)

    y_pred = lr.predict(X_test)  # Predict on test data
    r2 = r2_score(y_test, y_pred)  # Calculate R2 score
    mse = mean_squared_error(y_test, y_pred)  # Calculate Mean Squared Error

    print(f"R² score on test set: {r2:.4f}")  # Print R2 score
    print(f"Mean Squared Error on test set: {mse:.4f}")  # Print MSE

    plt.figure(figsize=(10, 6))  # Create figure size 10x6
    plt.scatter(y_test, y_pred, alpha=0.7, label='Predictions', color='blue', edgecolors='k')  # Scatter plot predictions vs actual
    plt.plot([y.min(), y.max()], [y.min(), y.max()], 'r--', label='Perfect prediction')  # Red dashed line for perfect prediction
    plt.xlabel('Actual Error Counts')  # X axis label
    plt.ylabel('Predicted Error Counts')  # Y axis label
    plt.title('ML Regression: Actual vs Predicted Error Counts\nPredicting Anomalies by Time Window')  # Plot title
    plt.legend()  # Show legend
    plt.grid(True)  # Show grid
    plt.text(0.05, 0.95, 'Blue dots: Predicted vs Actual\nRed dashed line: Perfect prediction', transform=plt.gca().transAxes,
             fontsize=9, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))  # Add annotation

    # Check if --save-images argument is provided
    if "--save-images" in sys.argv:  # Check if user requested to save image
        import os  # Import os for path handling
        save_folder = sys.argv[sys.argv.index("--save-images") + 1]  # Get save folder path
        filename = os.path.join(save_folder, "Analyzer_ML_regress_model.png")  # Create full file path
        plt.savefig(filename)  # Save plot to file
        print(f"Saved image to {filename}")  # Print saved file path
    else:
        plt.show()  # Show plot on screen

    return lr  # Return trained LinearRegression model
