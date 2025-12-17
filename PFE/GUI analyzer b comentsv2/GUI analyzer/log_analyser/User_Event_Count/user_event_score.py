import sys                                                                      # Importe le module sys pour interagir avec l'interpréteur Python
import os                                                                       # Importe le module os pour les opérations sur le système de fichiers
import re                                                                       # Importe le module re pour les expressions régulières
import tkinter as tk                                                            # Importe tkinter pour l'interface graphique
import tkinter.ttk as ttk                                                       # Importe ttk pour les widgets thématiques tkinter
from collections import defaultdict                                             # Importe defaultdict pour les dictionnaires avec valeurs par défaut

# Level weights mapping
LEVEL_WEIGHTS = {                                                               # Dictionnaire des poids associés à chaque niveau de log
    "INFO": 1,                                                                  # Poids 1 pour le niveau INFO
    "DEBUG": 2,                                                                 # Poids 2 pour le niveau DEBUG
    "WARNING": 3,                                                               # Poids 3 pour le niveau WARNING
    "ERROR": 5,                                                                 # Poids 5 pour le niveau ERROR
    "CRITICAL": 7,                                                              # Poids 7 pour le niveau CRITICAL
    "FATAL": 9,                                                                 # Poids 9 pour le niveau FATAL
    "ALERT": 9                                                                  # Poids 9 pour le niveau ALERT
}

def parse_log_file(filepath):                                                   # Fonction pour parser un fichier de log Odoo
    """                                                                         # Docstring de la fonction
    Parse the Odoo log file line by line extracting timestamp, user, level, message.
    Returns a nested dict: results[user][message] = {count, level, weight, score}
    """
    pattern1 = re.compile(                                                       # Premier pattern regex
        r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) "           # Pattern pour le timestamp
        r"\d+ "                                                                 # Pattern pour le PID
        r"(?P<level>[A-Z]+) "                                                   # Pattern pour le niveau de log
        r"(?P<user>\w+) "                                                       # Pattern pour l'utilisateur
        r"[\w\.]+: "                                                            # Pattern pour le module
        r"(?P<message>.+)"                                                      # Pattern pour le message
    )
    pattern2 = re.compile(                                                       # Deuxième pattern regex alternatif
        r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) "           # Pattern pour le timestamp
        r"\d+ "                                                                 # Pattern pour le PID
        r"(?P<level>[A-Z]+) "                                                   # Pattern pour le niveau de log
        r"(?P<user>\S+) "                                                       # Pattern pour le champ utilisateur plus large
        r"[\w\.]+: "                                                            # Pattern pour le module
        r"(?P<message>.+)"                                                      # Pattern pour le message
    )
    results = defaultdict(lambda: defaultdict(lambda: {"count": 0, "level": "", "weight": 0, "score": 0}))  # Structure de données pour stocker les résultats
    if not os.path.isfile(filepath):                                            # Vérifie si le fichier existe
        print(f"Error: Log file {filepath} not found.")                         # Affiche un message d'erreur si le fichier n'existe pas
        sys.exit(1)                                                             # Quitte le programme avec un code d'erreur
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:          # Ouvre le fichier en mode lecture
        for line in f:                                                          # Parcourt chaque ligne du fichier
            match = pattern1.match(line)                                        # Essaie de matcher la ligne avec le premier pattern
            if not match:                                                       # Si le premier pattern ne correspond pas
                match = pattern2.match(line)                                    # Essaie avec le deuxième pattern
            if match:                                                          # Si un pattern correspond
                d = match.groupdict()                                           # Récupère les groupes nommés
                user = d["user"]                                                # Extrait l'utilisateur
                level = d["level"]                                              # Extrait le niveau de log
                message = d["message"].strip()                                  # Extrait et nettoie le message
                weight = LEVEL_WEIGHTS.get(level, 0)                            # Récupère le poids associé au niveau
                key = (message, level)                                          # Crée une clé composite (message, niveau)
                entry = results[user].get(key)                                  # Récupère l'entrée existante
                if entry:                                                       # Si l'entrée existe déjà
                    entry["count"] += 1                                         # Incrémente le compteur
                    entry["score"] = entry["count"] * entry["weight"]           # Recalcule le score
                else:                                                           # Si nouvelle entrée
                    results[user][key] = {                                      # Crée une nouvelle entrée
                        "count": 1,                                             # Initialise le compteur à 1
                        "level": level,                                         # Stocke le niveau
                        "weight": weight,                                       # Stocke le poids
                        "score": weight                                         # Initialise le score
                    }
    converted_results = defaultdict(dict)                                       # Dictionnaire pour les résultats convertis
    for user, messages in results.items():                                      # Parcourt les utilisateurs
        for (msg, lvl), data in messages.items():                              # Parcourt les messages
            converted_results[user][msg] = data                                # Convertit les clés composites en clés simples
    return converted_results                                                    # Retourne les résultats convertis

import statistics                                                               # Importe le module statistics pour les calculs statistiques

class UserEventScoreApp(tk.Tk):                                                 # Classe principale de l'application
    def __init__(self, log_file_path):                                         # Constructeur
        super().__init__()                                                      # Appelle le constructeur parent
        self.title("User Event Score Viewer")                                   # Définit le titre de la fenêtre
        self.geometry("900x700")                                                # Définit la taille de la fenêtre
        self.configure(bg="#1e1e2f")                                            # Configure la couleur de fond

        style = ttk.Style(self)                                                 # Crée un style ttk
        style.theme_use("clam")                                                 # Utilise le thème clam
        style.configure("Treeview",                                             # Configure le style Treeview
                        background="#2e2e3e",                                   # Couleur de fond
                        foreground="#dcdcdc",                                   # Couleur du texte
                        fieldbackground="#2e2e3e",                              # Couleur du champ
                        font=("Segoe UI", 10))                                 # Police
        style.map("Treeview",                                                  # Configure les états du Treeview
                  background=[("selected", "#4a90e2")],                         # Couleur de fond sélectionnée
                  foreground=[("selected", "white")])                           # Couleur du texte sélectionné

        frame = tk.Frame(self, bg="#1e1e2f")                                   # Crée un frame principal
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)                # Place le frame

        self.tree = ttk.Treeview(frame, columns=("Count", "Level", "Weight", "Score"), show="tree headings")  # Crée un Treeview
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)                # Place le Treeview

        self.tree.heading("#0", text="User / Event Message")                   # Configure l'en-tête de la colonne 0
        self.tree.heading("Count", text="Count")                               # Configure l'en-tête de la colonne Count
        self.tree.heading("Level", text="Level")                               # Configure l'en-tête de la colonne Level
        self.tree.heading("Weight", text="Weight")                             # Configure l'en-tête de la colonne Weight
        self.tree.heading("Score", text="Score")                               # Configure l'en-tête de la colonne Score

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview) # Crée une scrollbar verticale
        vsb.pack(side=tk.RIGHT, fill=tk.Y)                                     # Place la scrollbar
        self.tree.configure(yscrollcommand=vsb.set)                            # Lie la scrollbar au Treeview

        self.results = parse_log_file(log_file_path)                           # Parse le fichier de log
        self.calculate_anomaly_threshold()                                     # Calcule le seuil d'anomalie
        self.mark_anomalies()                                                  # Marque les utilisateurs anormaux
        self.populate_tree()                                                   # Remplit le Treeview

    def calculate_anomaly_threshold(self):                                      # Calcule le seuil d'anomalie
        user_total_scores = []                                                  # Liste pour stocker les scores totaux
        for user, messages in self.results.items():                             # Parcourt les utilisateurs
            total_score = sum(data["score"] for data in messages.values())     # Calcule le score total
            user_total_scores.append(total_score)                               # Ajoute à la liste
        if not user_total_scores:                                              # Si liste vide
            self.anomaly_threshold = None                                      # Pas de seuil
            return
        sorted_scores = sorted(user_total_scores)                               # Trie les scores
        index_99 = int(len(sorted_scores) * 0.99)                              # Calcule l'index du 99ème percentile
        filtered_scores = sorted_scores[:index_99] if index_99 > 0 else sorted_scores  # Filtre les scores extrêmes
        if not filtered_scores:                                                # Si liste filtrée vide
            self.anomaly_threshold = None                                      # Pas de seuil
            return
        median = statistics.median(filtered_scores)                            # Calcule la médiane
        mad = statistics.median([abs(x - median) for x in filtered_scores])    # Calcule la MAD
        self.anomaly_threshold = median + 3 * mad                              # Calcule le seuil (médiane + 3*MAD)

    def mark_anomalies(self):                                                  # Marque les utilisateurs anormaux
        if self.anomaly_threshold is None:                                    # Si pas de seuil
            return
        self.anomalous_users = set()                                           # Ensemble pour les utilisateurs anormaux
        for user, messages in self.results.items():                             # Parcourt les utilisateurs
            total_score = sum(data["score"] for data in messages.values())     # Calcule le score total
            if total_score > self.anomaly_threshold:                           # Si score > seuil
                self.anomalous_users.add(user)                                # Ajoute à l'ensemble

    def populate_tree(self):                                                   # Remplit le Treeview avec les données
        self.tree.delete(*self.tree.get_children())                            # Efface les données existantes
        for user, messages in self.results.items():                             # Parcourt les utilisateurs
            total_score = sum(data["score"] for data in messages.values())     # Calcule le score total
            if hasattr(self, "anomalous_users") and user in self.anomalous_users:  # Si utilisateur anormal
                user_label = f"⚠️ {user} (Total Score: {total_score})"          # Crée un label avec avertissement
                user_id = self.tree.insert("", "end", text=user_label, open=True, tags=("anomaly",))  # Ajoute avec tag anomalie
            else:                                                              # Si utilisateur normal
                user_label = f"{user} (Total Score: {total_score})"           # Crée un label normal
                user_id = self.tree.insert("", "end", text=user_label, open=True)  # Ajoute au Treeview
            level_groups = {}                                                  # Dictionnaire pour grouper par niveau
            for message, data in messages.items():                             # Parcourt les messages
                level = data["level"]                                          # Récupère le niveau
                if level not in level_groups:                                  # Si niveau pas encore vu
                    level_groups[level] = []                                  # Initialise la liste
                level_groups[level].append((message, data))                   # Ajoute le message
            for level, msgs in level_groups.items():                          # Parcourt les niveaux
                level_score = sum(data["score"] for _, data in msgs)          # Calcule le score du niveau
                level_label = f"{level} (Total Score: {level_score})"          # Crée le label du niveau
                level_id = self.tree.insert(user_id, "end", text=level_label, open=True)  # Ajoute le niveau
                for message, data in msgs:                                    # Parcourt les messages du niveau
                    label = message                                           # Utilise le message comme label
                    self.tree.insert(level_id, "end", text=label,             # Ajoute le message
                                     values=(data["count"], data["level"], data["weight"], data["score"]))  # Avec ses valeurs
        self.tree.column("Count", anchor="center")                            # Centre la colonne Count
        self.tree.column("Weight", anchor="center")                           # Centre la colonne Weight
        self.tree.column("Score", anchor="center")                            # Centre la colonne Score
        self.tree.tag_configure("anomaly", foreground="red")                  # Configure le style pour les anomalies

def main():                                                                   # Fonction principale
    if len(sys.argv) < 2:                                                     # Si pas d'argument
        print("Usage: python user_event_score.py <log_file_path>")            # Affiche l'usage
        sys.exit(1)                                                           # Quitte avec erreur
    log_file_path = sys.argv[1]                                               # Récupère le chemin du fichier
    app = UserEventScoreApp(log_file_path)                                    # Crée l'application
    app.mainloop()                                                            # Lance la boucle principale

if __name__ == "__main__":                                                    # Si exécuté directement
    main()                                                                    # Appelle la fonction principale