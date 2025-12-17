

import re  # Module pour les expressions régulières
from scripts.install_utils import install_and_import  # Fonction personnalisée pour installer/importer dynamiquement des modules

nltk = install_and_import("nltk")  # Importation de la bibliothèque NLTK
from nltk.corpus import stopwords  # Importation de la liste des mots vides (stopwords)
from nltk.stem import WordNetLemmatizer  # Importation du lemmatiseur WordNet

# Téléchargement des ressources nécessaires de NLTK (si non déjà présentes)
nltk.download('stopwords')  # Liste des mots fréquents à ignorer
nltk.download('wordnet')  # Base de données pour le lemmatiseur
nltk.download('omw-1.4')  # Mots multilingues liés à WordNet

stop_words = set(stopwords.words('english'))  # Création d'un ensemble de mots vides en anglais
lemmatizer = WordNetLemmatizer()  # Initialisation du lemmatiseur WordNet

# Fonction de nettoyage de texte
def clean_text(text):
    # Nettoyage de base : mettre en minuscule, supprimer caractères spéciaux, chiffres, espaces multiples
    text = text.lower()  # Conversion en minuscules
    text = re.sub(r'[^a-z\\s]', ' ', text)  # Supprime tout sauf les lettres et espaces
    text = re.sub(r'\\d+', ' ', text)  # Supprime les chiffres
    text = re.sub(r'\\s+', ' ', text).strip()  # Réduit les espaces multiples à un seul

    # Suppression des mots vides
    words = text.split()  # Découpe le texte en mots
    words = [word for word in words if word not in stop_words]  # Garde uniquement les mots significatifs

    # Lemmatisation des mots
    words = [lemmatizer.lemmatize(word) for word in words]  # Réduction des mots à leur forme de base

    return ' '.join(words)  # Retourne le texte nettoyé sous forme d'une chaîne
