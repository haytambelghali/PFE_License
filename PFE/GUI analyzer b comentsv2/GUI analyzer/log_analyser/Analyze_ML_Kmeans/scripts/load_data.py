import pandas as pd  # Importation de pandas pour manipuler les données sous forme de DataFrame

# Fonction pour charger les logs depuis un fichier, en séparant horodatage et message
def load_log_data(filepath):
    # Charger les données de log ligne par ligne et extraire le timestamp et le message
    timestamps = []  # Liste pour stocker les timestamps
    messages = []  # Liste pour stocker les messages

    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:  # Ouverture du fichier avec gestion d'erreurs d'encodage
            for line in f:
                try:
                    line = line.strip()  # Suppression des espaces autour de la ligne
                except Exception as inner_e:
                    print(f"Error decoding line: {inner_e}")  # En cas d'erreur lors du strip
                    continue
                if not line:
                    continue  # Ignorer les lignes vides

                # On suppose que le timestamp est toujours sur les 23 premiers caractères
                # Exemple : '2025-04-19 12:08:21,094 message ici'
                if len(line) > 24 and line[23] == ' ':  # Si le format attendu est respecté
                    timestamp = line[:23]  # Extraction du timestamp
                    message = line[24:]  # Extraction du message
                else:
                    # Cas de format inattendu : on tente de séparer avec le 1er espace
                    parts = line.split(' ', 1)
                    if len(parts) == 2:
                        timestamp, message = parts
                    else:
                        timestamp = ''
                        message = line
                timestamps.append(timestamp)  # Ajout du timestamp à la liste
                messages.append(message)  # Ajout du message à la liste

        df = pd.DataFrame({'timestamp': timestamps, 'message': messages})  # Création d’un DataFrame pandas
        print(f"Loaded {len(df)} log entries from {filepath}")  # Affichage du nombre de logs chargés
        return df  # Retourne le DataFrame
    except Exception as e:
        print(f"Error loading log data: {e}")  # Affiche l'erreur si le fichier n'est pas lisible
        return pd.DataFrame(columns=['timestamp', 'message'])  # Retourne un DataFrame vide en cas d’erreur

# Fonction pour charger simplement les lignes brutes du fichier de log
def load_log_lines(filepath):
    """
    Charge les lignes du fichier log sous forme de liste de chaînes brutes.
    """
    lines = []  # Liste pour stocker les lignes du fichier
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:  # Ouverture du fichier
            for line in f:
                line = line.strip()  # Supprime les espaces en début/fin de ligne
                if line:
                    lines.append(line)  # Ajoute la ligne si elle n’est pas vide
        print(f"Loaded {len(lines)} log lines from {filepath}")  # Affiche le nombre de lignes chargées
        return lines  # Retourne la liste des lignes
    except Exception as e:
        print(f"Error loading log lines: {e}")  # Affiche une erreur si chargement échoue
        return []  # Retourne une liste vide

# Fonction pour extraire le niveau de log (INFO, WARNING, ERROR...) depuis une ligne de log
def extract_log_level(log_line):
    """
    Extrait le niveau de log depuis une ligne.
    Suppose que le niveau est un mot en majuscules (ex. : ERROR, WARNING, INFO) après le timestamp.
    """
    import re  # Import du module des expressions régulières
    match = re.search(r'\b(INFO|WARNING|ERROR|DEBUG|CRITICAL|FATAL)\b', log_line)  # Recherche du niveau de log
    if match:
        return match.group(0)  # Retourne le niveau trouvé
    else:
        return "INFO"  # Retourne INFO par défaut si aucun niveau trouvé
