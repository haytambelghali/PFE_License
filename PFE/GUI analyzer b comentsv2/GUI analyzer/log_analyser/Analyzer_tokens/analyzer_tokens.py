import subprocess                                                                       # Module pour exécuter des commandes système
import sys                                                                              # Module pour interagir avec l'interpréteur Python
import datetime                                                                         # Module pour manipuler les dates et heures
from collections import defaultdict                                                     # Pour les dictionnaires avec valeurs par défaut
import re                                                                               # Pour les expressions régulières
import os                                                                               # Pour les opérations sur le système de fichiers

def install_and_import(package):                                                        # Fonction pour installer et importer un package
    import importlib                                                                    # Module pour importer dynamiquement
    try:
        return importlib.import_module(package)                                         # Essaie d'importer le package
    except ImportError:                                                                 # Si le package n'est pas installé
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])           # Installe le package
        return importlib.import_module(package)                                         # Importe le package après installation

plt = install_and_import("matplotlib.pyplot")                                           # Installe/importe matplotlib.pyplot
import matplotlib.dates as mdates                                                       # Pour le formatage des dates dans les graphiques

plt = install_and_import("matplotlib.pyplot")                                           # Double import (à supprimer)
import matplotlib.dates as mdates                                                       # Double import (à supprimer)

requests = install_and_import("requests")                                               # Installe/importe le module requests

def get_odoo_databases(url="http://localhost:8069"):                                    # Fonction pour récupérer les bases Odoo via API
    try:
        response = requests.post(f"{url}/web/database/list", json={})                    # Requête POST à l'API Odoo
        if response.ok:                                                                 # Si la requête réussit
            return response.json().get("result", [])                                     # Retourne la liste des bases
    except Exception as e:                                                              # En cas d'erreur
        print(f"Could not connect to Odoo: {e}")                                        # Affiche l'erreur
    return []                                                                           # Retourne une liste vide en cas d'échec

def categorize_log(line):                                                               # Fonction pour catégoriser les logs
    line_lower = line.lower()                                                           # Convertit en minuscules
    if "fatal" in line_lower:                                                           # Détection des niveaux de log
        return "fatal"                                                                  # Retourne 'fatal'
    if "alert" in line_lower:
        return "alert"                                                                  # Retourne 'alert'
    if "notice" in line_lower:
        return "notice"                                                                 # Retourne 'notice'
    if "critical" in line_lower:
        return "critical"                                                               # Retourne 'critical'
    if any(neg in line_lower for neg in ["no error", "without error", "no exception"]):
        return "info"                                                                   # Retourne 'info' pour les faux positifs
    if any(word in line_lower for word in ["error", "exception", "failed"]):
        return "error"                                                                  # Retourne 'error'
    elif any(word in line_lower for word in ["warning", "warn"]):
        return "warning"                                                                # Retourne 'warning'
    elif any(word in line_lower for word in ["debug", "trace"]):
        return "debug"                                                                  # Retourne 'debug'
    return "info"                                                                       # Par défaut retourne 'info'

def classify_source(line, databases):                                                   # Fonction pour classifier la source des logs
    ignored_user_names = ["admin", "guest", "root", "public", "anonymous"]              # Noms d'utilisateurs à ignorer
    user_match = re.search(r"user\s+(\w+)\s*\(admin\)", line, re.IGNORECASE)            # Recherche d'utilisateur admin
    if user_match:
        return ("user", user_match.group(1).lower())                                    # Retourne le type 'user'
    uid_match = re.search(r"uid=(\d+)", line, re.IGNORECASE)                            # Recherche d'UID
    if uid_match:
        return ("user", uid_match.group(1))                                             # Retourne le type 'user' avec UID
    module_match = re.search(r"odoo\.addons\.([a-zA-Z0-9_]+)\.", line)                  # Recherche de module
    if module_match:
        return ("module", module_match.group(1).lower())                                # Retourne le type 'module'
    model_match = re.search(r"Model\s+'([^']+)'", line)                                 # Recherche de modèle
    if model_match:
        return ("model", model_match.group(1).lower())                                  # Retourne le type 'model'
    db_match = re.search(r"\b(INFO|ERROR|WARNING|DEBUG|TRACE)\b\s+(\S+)\s+odoo\.", line)  # Recherche de base de données
    if db_match:
        name = db_match.group(2).lower()                                                # Récupère le nom
        if name in ignored_user_names:                                                  # Si nom ignoré
            return ("user", name)                                                       # Retourne 'user'
        elif name in known_databases:                                                   # Si base connue
            return ("database", name)                                                   # Retourne 'database'
        else:
            return ("user", name)                                                       # Sinon retourne 'user'
    return ("unknown", "unknown")                                                       # Par défaut retourne 'unknown'

def extract_timestamp(line):                                                            # Fonction pour extraire les timestamps
    match = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})", line)              # Pattern pour timestamp
    if match:                                                                           # Si correspondance
        try:
            return datetime.datetime.strptime(match.group(1), "%Y-%m-%d %H:%M:%S,%f")   # Convertit en datetime
        except ValueError:                                                              # En cas d'erreur
            return None                                                                 # Retourne None
    return None                                                                         # Retourne None si pas de correspondance

log_file_paths = []                                                                     # Liste pour les chemins des fichiers logs
for arg in sys.argv[1:]:                                                                # Parcourt les arguments
    if not arg.startswith("--"):                                                         # Ignore les options (--save-images)
        log_file_paths.append(arg)                                                       # Ajoute le chemin à la liste

if not log_file_paths:                                                                  # Si aucun fichier spécifié
    print("Error: At least one log file path argument is required.")                    # Affiche erreur
    exit(1)                                                                             # Quitte avec code d'erreur

lines = []                                                                              # Liste pour stocker les lignes de logs
for path in log_file_paths:                                                             # Parcourt les fichiers logs
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:                  # Ouvre le fichier
            lines.extend([line.strip() for line in f if line.strip()])                  # Ajoute les lignes non vides
    except FileNotFoundError:                                                           # Si fichier non trouvé
        print(f"Error: Log file {path} not found.")                                     # Affiche erreur
        exit(1)                                                                         # Quitte avec code d'erreur

stats_by_source = {                                                                     # Structure pour les stats par source
    "user": defaultdict(lambda: defaultdict(int)),                                      # Stats par utilisateur
    "module": defaultdict(lambda: defaultdict(int)),                                    # Stats par module
    "model": defaultdict(lambda: defaultdict(int)),                                     # Stats par modèle
    "database": defaultdict(lambda: defaultdict(int)),                                  # Stats par base de données
    "unknown": defaultdict(lambda: defaultdict(int)),                                   # Stats pour sources inconnues
}
time_series = defaultdict(lambda: defaultdict(int))                                     # Structure pour séries temporelles

databases = get_odoo_databases()                                                        # Récupère les bases Odoo via API
known_databases = [db.lower() for db in databases]                                      # Liste des bases en minuscules
database_name_from_api = None                                                           # Variable pour nom de base unique
if len(known_databases) == 1:                                                           # Si une seule base trouvée
    database_name_from_api = known_databases[0]                                         # Stocke son nom

for line in lines:                                                                      # Analyse chaque ligne de log
    category = categorize_log(line)                                                     # Catégorise la ligne
    source_type, source_name = classify_source(line, known_databases)                   # Classe la source
    if database_name_from_api and source_type == "database":                            # Si base unique connue
        if source_name == database_name_from_api:                                       # Si nom correspond
            source_type = "database"                                                    # Conserve le type database
        else:                                                                           # Sinon
            source_type = "user"                                                        # Traite comme utilisateur
    stats_by_source[source_type][source_name][category] += 1                            # Incrémente le compteur
    timestamp = extract_timestamp(line)                                                 # Extrait le timestamp
    if timestamp:                                                                       # Si timestamp valide
        time_series[category][timestamp] += 1                                           # Incrémente le compteur temporel
          
for bad_db_name in ["admin", "public"]:                                                 # Nettoie les noms de bases indésirables
    if bad_db_name in stats_by_source["database"]:                                      # Si présent dans les stats
        del stats_by_source["database"][bad_db_name]                                    # Supprime l'entrée
          
user_names = set(stats_by_source["user"].keys())                                        # Ensemble des noms d'utilisateurs
database_names = set(stats_by_source["database"].keys())                                # Ensemble des noms de bases
duplicates = user_names.intersection(database_names)                                    # Noms présents dans les deux
if duplicates:                                                                          # Si doublons trouvés
    print(f"Warning: Names appearing in both user and database categories: {', '.join(duplicates)}")  # Avertissement

colors = {                                                                              # Couleurs pour les niveaux de log
    "fatal": "#8B0000",                                                               # Rouge foncé pour fatal
    "alert": "#D35400",                                                               # Orange pour alert
    "notice": "#1ABC9C",                                                              # Turquoise pour notice
    "critical": "#C0392B",                                                            # Rouge pour critical
    "error": "#E74C3C",                                                               # Rouge clair pour error
    "warning": "#F1C40F",                                                             # Jaune pour warning
    "info": "#3498DB",                                                                # Bleu pour info
    "debug": "#9B59B6",                                                               # Violet pour debug
    "trace": "#95A5A6"                                                                # Gris pour trace
}          
          
fig, axs = plt.subplots(1, 2, figsize=(20, 8))                                          # Crée une figure avec 2 sous-graphiques
source_types_to_plot = ["user", "module"]                                               # Types de sources à afficher
          
for ax, source_type in zip(axs.flatten(), source_types_to_plot):                        # Pour chaque sous-graphique
    source_names = sorted(stats_by_source[source_type].keys())                          # Trie les noms de sources
    categories = sorted(set(cat for stats in stats_by_source[source_type].values() for cat in stats.keys()))  # Catégories uniques
    x = range(len(source_names))                                                        # Positions sur l'axe x

    bar_width = 0.08 if source_type == "module" else 0.15                               # Ajuste la largeur des barres

    for i, cat in enumerate(categories):                                                # Pour chaque catégorie
        values = [stats_by_source[source_type][source_name].get(cat, 0) for source_name in source_names]  # Valeurs à afficher
        label = cat.upper() if i == 0 else None                                         # Étiquette pour la légende
        ax.bar([x_pos + i * bar_width for x_pos in x], values, width=bar_width, label=label, color=colors.get(cat, "#7f8c8d"))  # Dessine les barres

    ax.set_xticks([x_pos + bar_width * (len(categories) / 2) for x_pos in x])           # Position des ticks
    ax.set_xticklabels(source_names, rotation=45, ha="right")                           # Étiquettes des ticks
    ax.set_ylabel("Number of Logs")                                                     # Label axe Y
    ax.set_title(f"Log events by {source_type}")                                        # Titre du graphique
    ax.grid(axis="y", linestyle="--", alpha=0.3)                                        # Grille horizontale

color_explanations = {                                                                  # Explications des couleurs
    "FATAL": "Fatal error",                                                             # Description pour fatal
    "ALERT": "Alert message",                                                           # Description pour alert
    "NOTICE": "Notice message",                                                         # Description pour notice
    "CRITICAL": "Critical error",                                                       # Description pour critical
    "ERROR": "Error message",                                                           # Description pour error
    "WARNING": "Warning message",                                                       # Description pour warning
    "INFO": "Informational message",                                                    # Description pour info
    "DEBUG": "Debugging message",                                                       # Description pour debug
    "TRACE": "Trace message"                                                            # Description pour trace
}          
          
fig.tight_layout()                                                                      # Ajuste l'espacement
fig.subplots_adjust(hspace=0.3, wspace=0.2)                                             # Ajustements supplémentaires

total_counts = defaultdict(int)                                                         # Compteurs totaux par catégorie
for source_type in stats_by_source:                                                     # Pour chaque type de source
    for source_name in stats_by_source[source_type]:                                    # Pour chaque source
        for cat in stats_by_source[source_type][source_name]:                           # Pour chaque catégorie
            total_counts[cat] += stats_by_source[source_type][source_name][cat]         # Cumule les totaux

plt.figure(figsize=(6, 6))                                                              # Nouvelle figure pour le camembert
categories = sorted(total_counts.keys())                                                # Catégories triées
plt.pie([total_counts[cat] for cat in categories], labels=[cat.upper() for cat in categories], colors=[colors.get(cat, "#7f8c8d") for cat in categories], autopct='%1.1f%%', startangle=140)  # Camembert
plt.title("Overall Log Type Distribution")                                              # Titre du camembert
plt.tight_layout()                                                                      # Ajuste l'espacement

database_event_counts = defaultdict(int)                                                # Compteurs pour les événements de base
if stats_by_source["database"]:                                                         # Si des logs de base existent
    for source_name in stats_by_source["database"]:                                     # Pour chaque base
        for cat in stats_by_source["database"][source_name]:                            # Pour chaque catégorie
            database_event_counts[cat] += stats_by_source["database"][source_name][cat] # Cumule les totaux

    if database_event_counts:                                                           # Si des événements trouvés
        plt.figure(figsize=(6, 6))                                                      # Nouvelle figure pour le donut
        db_categories = sorted(database_event_counts.keys())                            # Catégories triées
        wedges, texts, autotexts = plt.pie(                                             # Crée un diagramme en donut
            [database_event_counts[cat] for cat in db_categories],
            labels=[cat.upper() for cat in db_categories],
            colors=[colors.get(cat, "#7f8c8d") for cat in db_categories],
            autopct='%1.1f%%',
            startangle=140,
            wedgeprops=dict(width=0.4)
        )
        plt.title(f"Frequency of events for the database: {database_name_from_api}")   # Titre du donut
        plt.tight_layout()                                                             # Ajuste l'espacement

plt.show()                                                                      # Affiche les graphiques

explanation_text = """                                                       # Texte d'explication
This visualization provides a comprehensive analysis of log entries by user and log type.
- The grouped bar chart shows the count of each log type per user.
- The pie chart displays the overall distribution of log types.
- The time series plot illustrates how log counts vary over time for each log type.
- This helps identify users generating more errors or warnings, overall log trends, and temporal patterns.
"""

print(explanation_text)                                                             # Affiche l'explication