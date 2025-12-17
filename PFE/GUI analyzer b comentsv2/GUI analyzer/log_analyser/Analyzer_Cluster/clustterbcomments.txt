import subprocess                                                                                                   # Pour exécuter des commandes système
import sys                                                                                                          # Pour accéder aux arguments système

def install_and_import(package):                                                                                    # Fonction pour installer puis importer un package
    import importlib                                                                                                # Importation dynamique de modules
    try:
        return importlib.import_module(package)                                                                     # Importation si le module est déjà présent
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])                                    # Installation du package via pip
        return importlib.import_module(package)                                                                     # Importation après installation

tk = install_and_import("tkinter")                                                                                  # Importer tkinter dynamiquement
ttk = install_and_import("tkinter.ttk")                                                                             # Importer ttk dynamiquement
import re                                                                                                           # Expressions régulières
from collections import defaultdict                                                                                 # Dictionnaire avec valeurs par défaut
import sys                                                                                                          # Accès aux arguments de la ligne de commande

import tkinter as tk                                                                                                # Import standard de tkinter
import tkinter.ttk as ttk                                                                                           # Import standard de ttk
import re                                                                                                           # Répétition inutile mais inoffensive
from collections import defaultdict                                                                                 # Répétition inutile mais inoffensive
import os                                                                                                           # Pour vérifier l'existence des fichiers

def parse_logs(filepaths):                                                                                          # Fonction pour parser plusieurs fichiers de logs
    """
    Parse multiple log files and organize logs by user and level.
    Supports two log formats.
    """
    pattern1 = re.compile(                                                                                          # Premier format de log avec utilisateur
        r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) "
        r"(?P<pid>\d+) "
        r"(?P<level>[A-Z]+) "
        r"(?P<user>\w+) "
        r"(?P<module>[\w\.]+): "
        r"(?P<message>.+)"
    )
    pattern2 = re.compile(                                                                                          # Deuxième format de log sans utilisateur
        r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) "
        r"(?P<pid>\d+) "
        r"(?P<level>[A-Z]+) "
        r"\? "
        r"(?P<module>[\w\.]+): "
        r"(?P<message>.+)"
    )
    logs_by_user = defaultdict(lambda: defaultdict(list))                                                           # Initialisation d’un dictionnaire imbriqué
    for filepath in filepaths:                                                                                      # Parcours de chaque fichier
        if not os.path.isfile(filepath):                                                                            # Vérification de l’existence du fichier
            print(f"Warning: Log file {filepath} not found, skipping.")                                             # Avertissement si fichier absent
            continue
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:                                          # Lecture du fichier
            for line in f:                                                                                          # Lecture ligne par ligne
                match = pattern1.match(line)                                                                        # Tentative de correspondance avec le format 1
                if not match:
                    match = pattern2.match(line)                                                                    # Sinon, tentative avec le format 2
                if match:
                    d = match.groupdict()                                                                           # Récupération des groupes nommés
                    user = d.get("user", "unknown")                                                                 # Récupération de l'utilisateur ou "unknown"
                    level = d["level"]                                                                              # Récupération du niveau
                    message = d["message"]                                                                          # Récupération du message
                    logs_by_user[user][level].append(message)                                                       # Ajout du message à la structure
    return logs_by_user                                                                                             # Retourner la structure finale

class LogClusterApp(tk.Tk):                                                                                         # Classe principale de l'application
    def __init__(self, log_file_paths):                                                                             # Constructeur
        super().__init__()                                                                                          # Initialisation de la fenêtre tkinter
        self.title("Log Clustering Viewer")                                                                         # Titre de la fenêtre
        self.geometry("900x700")                                                                                    # Dimensions de la fenêtre
        self.configure(bg="#1e1e2f")                                                                                # Couleur de fond sombre

        style = ttk.Style(self)                                                                                     # Définition du style
        style.theme_use("clam")                                                                                     # Utilisation du thème "clam"
        style.configure("Treeview",                                                                                 # Style pour Treeview
                        background="#2e2e3e",
                        foreground="#dcdcdc",
                        fieldbackground="#2e2e3e",
                        font=("Segoe UI", 10))
        style.map("Treeview",                                                                                       # Style en cas de sélection
                  background=[("selected", "#4a90e2")],
                  foreground=[("selected", "white")])

        frame = tk.Frame(self, bg="#1e1e2f")                                                                      # Conteneur principal pour le tableau
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)                                                     # Placement du conteneur

        self.tree = ttk.Treeview(frame)                                                                             # Création du Treeview
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)                                                     # Placement du Treeview

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)                                                    # Scrollbar verticale
        vsb.pack(side=tk.RIGHT, fill=tk.Y)                                                                          # Placement de la scrollbar
        self.tree.configure(yscrollcommand=vsb.set)                                                                 # Liaison avec le Treeview

        filter_frame = tk.Frame(self, bg="#1e1e2f")                                                               # Cadre pour les filtres
        filter_frame.pack(fill=tk.X, padx=10, pady=5)                                                               # Placement du cadre

        tk.Label(filter_frame, text="Filter by User:", bg="#1e1e2f", fg="white").pack(side=tk.LEFT)               # Label utilisateur
        self.user_filter_var = tk.StringVar()                                                                       # Variable utilisateur
        self.user_filter_entry = tk.Entry(filter_frame, textvariable=self.user_filter_var)                          # Champ utilisateur
        self.user_filter_entry.pack(side=tk.LEFT, padx=5)
        self.user_filter_var.trace_add("write", self.apply_filters)                                                 # Lier l'événement de saisie

        tk.Label(filter_frame, text="Filter by Level:", bg="#1e1e2f", fg="white").pack(side=tk.LEFT, padx=(10,0)) # Label niveau
        self.level_filter_var = tk.StringVar()                                                                      # Variable niveau
        self.level_filter_entry = tk.Entry(filter_frame, textvariable=self.level_filter_var)                        # Champ niveau
        self.level_filter_entry.pack(side=tk.LEFT, padx=5)
        self.level_filter_var.trace_add("write", self.apply_filters)                                                # Lier l'événement de saisie

        self.logs = parse_logs(log_file_paths)                                                                      # Parser les fichiers de log
        self.filtered_logs = self.logs                                                                              # Initialiser les logs filtrés
        self.populate_tree()                                                                                        # Remplir le Treeview

    def apply_filters(self, *args):                                                                                 # Appliquer les filtres utilisateur et niveau
        user_filter = self.user_filter_var.get().lower()                                                            # Récupérer le filtre utilisateur
        level_filter = self.level_filter_var.get().lower()                                                          # Récupérer le filtre niveau
        self.filtered_logs = defaultdict(lambda: defaultdict(list))                                                 # Réinitialiser la structure filtrée
        for user, levels in self.logs.items():                                                                      # Parcourir chaque utilisateur
            if user_filter not in user.lower(): continue                                                            # Filtrage utilisateur
            for level, messages in levels.items():                                                                  # Parcourir chaque niveau
                if level_filter not in level.lower(): continue                                                      # Filtrage niveau
                self.filtered_logs[user][level].extend(messages)                                                    # Ajouter les messages filtrés
        self.populate_tree()                                                                                        # Rafraîchir l'affichage

    def populate_tree(self):                                                                                        # Remplir le Treeview avec les données filtrées
        self.tree.delete(*self.tree.get_children())                                                                 # Effacer les anciennes données
        for user, levels in self.filtered_logs.items():                                                             # Parcourir les utilisateurs
            if self.user_filter_var.get().lower() not in user.lower(): continue                                     # Appliquer le filtre
            user_id = self.tree.insert("", "end", text=user, open=True)                                             # Ajouter le nœud utilisateur
            for level, messages in levels.items():                                                                  # Parcourir les niveaux de logs
                if self.level_filter_var.get().lower() not in level.lower(): continue                               # Appliquer le filtre
                level_id = self.tree.insert(user_id, "end", text=level, open=True)                                  # Ajouter le nœud niveau
                for msg in messages:                                                                                # Parcourir les messages
                    self.tree.insert(level_id, "end", text=msg)                                                     # Ajouter le message au Treeview

if __name__ == "__main__":                                                                                          # Point d'entrée du programme
    import os                                                                                                       # Importation d’os (encore) pour vérifier le fichier
    log_files = []                                                                                                  # Liste vide par défaut
    if len(sys.argv) > 1:
        log_files = sys.argv[1:]                                                                                    # Récupérer les fichiers passés en arguments
    else:
        default_log_path = r"C:\Users\zakar\Desktop\GUI analyzer b comentsv2\GUI analyzer\log_analyser\odoo.log"    # Fichier par défaut
        if os.path.isfile(default_log_path):                                                                        # Vérifier s’il existe
            log_files = [default_log_path]                                                                          # L’utiliser si disponible
        else:
            print("Error: No log file paths provided and default log file not found.")                              # Erreur si rien trouvé
            sys.exit(1)

    app = LogClusterApp(log_files)                                                                                  # Créer l’application
    app.mainloop()                                                                                                  # Démarrer la boucle principale
