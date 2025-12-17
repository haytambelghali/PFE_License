from datetime import datetime  # Importation du module datetime pour manipuler les dates et heures
import re  # Importation du module re pour l’utilisation des expressions régulières (regex)

def parse_log_line(line):  # Définition de la fonction de parsing d'une ligne de log
    """
    Analyse une ligne de log Odoo et en extrait les informations clés.

    Args:
        line (str): Ligne de log brute à analyser

    Returns:
        dict or None: Dictionnaire des champs extraits ou None si le format est invalide
    """
    import datetime as dt
    pattern1 = (  # Premier motif regex à utiliser pour parser la ligne
        r'(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})\s+'  # Timestamp avec millisecondes
        r'(?P<pid>\d+)\s+'  # PID du processus
        r'(?P<level>\w+)\s+'  # Niveau de log (INFO, ERROR, WARNING, etc.)
        r'(?P<user>\w+|None)\s+'  # Utilisateur associé ou 'None'
        r'(?P<module>[\w\.]+):\s+'  # Nom du module (possiblement avec des points)
        r'(?P<message>.+)'  # Message restant
    )
    pattern2 = (  # Deuxième motif regex alternatif pour gérer d'autres formats
        r'(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})\s+'
        r'(?P<pid>\d+)\s+'
        r'(?P<level>\w+)\s+'
        r'(?P<user>\S+)\s+'
        r'(?P<module>[\w\.]+):\s+'
        r'(?P<message>.+)'
    )
    
    match = re.match(pattern1, line)  # Tente de matcher la ligne avec le premier motif
    if not match:  # Si le premier motif ne correspond pas
        match = re.match(pattern2, line)  # Tente avec le deuxième motif
    if not match:  # Si aucun motif ne correspond
        return None  # Retourne None

    data = match.groupdict()  # Extrait les groupes nommés du motif

    # Fix timestamp if seconds == 60
    ts_str = data['timestamp']
    try:
        dt.datetime.strptime(ts_str, '%Y-%m-%d %H:%M:%S,%f')
    except ValueError as e:
        if 'second must be in 0..59' in str(e):
            # Parse manually and fix seconds=60 by incrementing minute
            date_part, time_part = ts_str.split(' ')
            hh, mm, ss_ms = time_part.split(':')
            ss, ms = ss_ms.split(',')
            if ss == '60':
                ss = '00'
                mm = str((int(mm) + 1) % 60).zfill(2)
                # Handle hour increment if needed
                if mm == '00':
                    hh = str((int(hh) + 1) % 24).zfill(2)
                fixed_ts_str = f"{date_part} {hh}:{mm}:{ss},{ms}"
                data['timestamp'] = fixed_ts_str
            else:
                raise e
        else:
            raise e

    data['timestamp'] = dt.datetime.strptime(data['timestamp'], '%Y-%m-%d %H:%M:%S,%f')  # Convertit le timestamp en objet datetime
    data['pid'] = int(data['pid'])  # Convertit le PID en entier


    http_method_match = re.search(r'HTTP\s+(\w+)', data['message'])  # Recherche la méthode HTTP éventuelle
    data['http_method'] = http_method_match.group(1) if http_method_match else None  # Extrait la méthode HTTP si elle existe

    cpu_match = re.search(r'cpu=(\d+)', data['message'])  # Recherche le champ 'cpu='
    data['cpu'] = int(cpu_match.group(1)) if cpu_match else None  # Extrait la valeur de CPU en entier si elle existe

    mem_match = re.search(r'mem=(\d+)', data['message'])  # Recherche le champ 'mem='
    data['mem'] = int(mem_match.group(1)) if mem_match else None  # Extrait la valeur de mémoire en entier si elle existe

    # Data normalization
    if data['user'] in ['None', '?', '']:
        data['user'] = 'unknown'
    data['level'] = data['level'].upper()
    valid_levels = {"INFO", "WARNING", "ERROR", "CRITICAL", "ALERT", "ALARM", "DEBUG", "NOTICE"}
    if data['level'] not in valid_levels:
        data['level'] = 'OTHER'

    return data  # Retourne le dictionnaire des valeurs extraites

def convert_timestamp_to_window(timestamp, window_minutes):  # Définit la fonction de conversion du timestamp en début de fenêtre
    """
    Arrondit un timestamp au début de sa fenêtre temporelle.

    Args:
        timestamp (datetime): Date/heure exacte à arrondir
        window_minutes (float): Durée de la fenêtre en minutes (peut être float)

    Returns:
        datetime: Timestamp arrondi au début de la fenêtre
    """
    import math
    window_seconds = window_minutes * 60
    timestamp_seconds = timestamp.timestamp()
    window_start_seconds = math.floor(timestamp_seconds / window_seconds) * window_seconds
    from datetime import datetime
    window_start = datetime.fromtimestamp(window_start_seconds)
    return window_start
