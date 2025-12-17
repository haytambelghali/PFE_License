import pandas as pd  # Importation de pandas pour la manipulation des tableaux de données
import re  # Importation du module re pour les expressions régulières
from datetime import datetime  # Importation du module datetime pour manipuler les dates

def parse_log_line(line):  # Définition de la fonction de parsing d'une ligne de log
    # Exemple de ligne de log attendu :
    # 2023-06-01 12:34:56,789 INFO module_name: message text
    # Regex qui capture le timestamp, le niveau, le module (optionnel) et le message
    pattern1 = r'^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})\s+(?P<level>\w+)\s+(?:(?P<module>[^:]+):\s+)?(?P<message>.*)$'  # Premier regex
    pattern2 = r'^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})\s+(?P<level>\w+)\s+(?P<user>\S+)\s+(?:(?P<module>[^:]+):\s+)?(?P<message>.*)$'  # Deuxième regex avec user
    match = re.match(pattern1, line)  # Compare la ligne de log avec le premier pattern
    if not match:  # Si le premier pattern ne correspond pas
        match = re.match(pattern2, line)  # Compare avec le deuxième pattern
    if match:  # Si un pattern correspond
        return match.groupdict()  # Retourne les groupes capturés en dict
    else:
        return None  # Retourne None si la ligne ne correspond pas

def preprocess_log(log_path):  # Définition de la fonction de pré-traitement du fichier de log
    records = []  # Liste où stocker tous les enregistrements extraits
    with open(log_path, 'r', encoding='utf-8', errors='replace') as f:  # Ouvre le fichier de log en lecture
        for line in f:
            parsed = parse_log_line(line.strip())  # Parse la ligne
            if parsed:
                records.append(parsed)  # Ajoute le dict à la liste si valide

    if not records:  # Si aucun enregistrement valide
        return pd.DataFrame()  # Retourne un DataFrame vide

    df = pd.DataFrame(records)  # Crée un DataFrame à partir des enregistrements extraits

    df['timestamp'] = pd.to_datetime(df['timestamp'], format='%Y-%m-%d %H:%M:%S,%f')  # Convertit la colonne timestamp en datetime
    df['hour'] = df['timestamp'].dt.hour  # Extrait l'heure du timestamp
    df['level_code'] = df['level'].astype('category').cat.codes  # Encode le niveau de log en code catégorie
    df['module_code'] = df['module'].astype('category').cat.codes  # Encode le module en code catégorie
    df['message_length'] = df['message'].apply(len)  # Calcule la longueur du message en nombre de caractères

    features = df[['hour', 'level_code', 'module_code', 'message_length']]  # Sélectionne uniquement les features utiles
    return features  # Retourne le DataFrame final prêt pour la détection d'anomalies
