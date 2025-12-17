import pandas as pd  # Pour la manipulation des données
from collections import defaultdict  # Pour créer un dictionnaire où les valeurs sont des listes par défaut
from config import TIME_WINDOW_MINUTES, LOGS_FILE_PATH  # Importe des constantes de configuration
from utils import parse_log_line, convert_timestamp_to_window  # Importe des fonctions utilitaires spécifiques

def parse_logs_grouped_by_window(log_file_path=None, group_by_window=True, window_minutes=None):  # Définit la fonction principale du parsing des logs
    """
    Parse les logs bruts et les regroupe par fenêtre temporelle.
    
    Args:
        log_file_path (str): Chemin du fichier de logs (optionnel).
        group_by_window (bool): Si True, regroupe par fenêtre de temps.
        window_minutes (float or None): Durée de la fenêtre en minutes (optionnel).
    
    Returns:
        pd.DataFrame: DataFrame des logs parsés, agrégés.
    """
    if log_file_path is None:  # Si aucun chemin fourni
        log_file_path = LOGS_FILE_PATH  # Utilise le chemin par défaut défini dans le fichier de configuration

    if window_minutes is None:
        window_minutes = TIME_WINDOW_MINUTES

    if group_by_window:  # Si le regroupement par fenêtre temporelle est demandé
        windowed_data = defaultdict(list)  # Dictionnaire où la clé est le début de la fenêtre, la valeur est une liste de logs

        with open(log_file_path, 'r') as f:  # Ouvre le fichier de logs en mode lecture
            for line in f:
                parsed = parse_log_line(line.strip())  # Parse la ligne du fichier de log
                if parsed is None:  # Si le parsing est invalide
                    continue  # Passe à la ligne suivante
                window_start = convert_timestamp_to_window(parsed['timestamp'], window_minutes)  # Convertit le timestamp en début de fenêtre
                windowed_data[window_start].append(parsed)  # Ajoute le log à la fenêtre correspondante

        records = []  # Liste des lignes agrégées à créer
        for window_start, logs in windowed_data.items():  # Parcourt chaque fenêtre temporelle
            error_count = sum(1 for log in logs if log['level'] == 'ERROR')  # Compte le nombre de logs ayant le niveau 'ERROR'
            modules = [log['module'] for log in logs]  # Liste des modules rencontrés
            users = [log['user'] for log in logs]  # Liste des utilisateurs rencontrés
            levels = [log['level'] for log in logs]  # Liste des niveaux de log rencontrés
            messages = [log['message'] for log in logs]  # Liste des messages rencontrés
            http_methods = [log['http_method'] for log in logs if log['http_method'] is not None]  # Liste des méthodes HTTP
            cpu_values = [log['cpu'] for log in logs if log['cpu'] is not None]  # Liste des valeurs CPU valides
            mem_values = [log['mem'] for log in logs if log['mem'] is not None]  # Liste des valeurs mémoire valides
            avg_cpu = sum(cpu_values) / len(cpu_values) if cpu_values else None  # Moyenne du CPU
            avg_mem = sum(mem_values) / len(mem_values) if mem_values else None  # Moyenne de la mémoire
            record = {  # Création du record agrégé final
                'window_start': window_start,
                'error_count': error_count,
                'modules': modules,
                'users': users,
                'levels': levels,
                'messages': messages,
                'http_methods': http_methods,
                'avg_cpu': avg_cpu,
                'avg_mem': avg_mem,
                'log_count': len(logs)  # Compte total de lignes de logs
            }
            records.append(record)  # Ajoute le record à la liste des records

        df = pd.DataFrame(records)  # Convertit la liste de dicts en DataFrame
    else:  # Si le regroupement par fenêtre n'est pas demandé
        records = []  # Liste des lignes détaillant chaque entrée du fichier
        with open(log_file_path, 'r') as f:
            for line in f:
                parsed = parse_log_line(line.strip())  # Parse la ligne du fichier
                if parsed is None:
                    continue  # Ignore si ligne invalide
                record = {  # Création du record détaillé
                    'timestamp': parsed['timestamp'],
                    'error_count': 1 if parsed['level'] == 'ERROR' else 0,
                    'modules': [parsed['module']],
                    'users': [parsed['user']],
                    'levels': [parsed['level']],
                    'messages': [parsed['message']],
                    'http_methods': [parsed['http_method']] if parsed['http_method'] else [],
                    'avg_cpu': parsed['cpu'],
                    'avg_mem': parsed['mem'],
                    'log_count': 1
                }
                records.append(record)  # Ajout du record à la liste
        df = pd.DataFrame(records)  # Création du DataFrame final détaillé

    return df  # Retourne le DataFrame construit
