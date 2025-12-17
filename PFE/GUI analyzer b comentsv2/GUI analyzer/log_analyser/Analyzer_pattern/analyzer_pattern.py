

import json                                                                                         # Importation du module json pour le traitement des fichiers JSON
import re                                                                                           # Importation du module re pour les expressions régulières
import sys                                                                                          # Importation du module sys pour interagir avec l’interpréteur
import os                                                                                           # Importation du module os pour la gestion des chemins et fichiers
import tkinter as tk                                                                                # Importation de tkinter pour l’interface graphique
from tkinter import ttk, messagebox, filedialog                                                     # Importation de composants spécifiques de tkinter
import pandas as pd                                                                                 # Importation de pandas pour manipuler les données tabulaires

base_dir = os.path.dirname(os.path.abspath(__file__))                                               # Définir le chemin du dossier de base

known_anomalies_path = os.path.join(base_dir, "known_anomalies.json")                               # Chemin vers le fichier des anomalies connues
false_positives_path = os.path.join(base_dir, "false_positives.json")                               # Chemin vers le fichier des faux positifs

def load_json_file(path, default=None):                                                             # Fonction pour charger un fichier JSON
    try:
        with open(path, "r") as f: return json.load(f)                                              # Lire et retourner le contenu JSON
    except FileNotFoundError: return default if default is not None else []                         # Retourner la valeur par défaut si fichier absent

def parse_logs(filepaths):                                                                          # Fonction pour parser plusieurs fichiers de logs
    pattern1 = re.compile(                                                                           # Premier pattern regex
        r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) "
        r"(?P<pid>\d+) "
        r"(?P<level>[A-Z]+) "
        r"(?P<user>\w+) "
        r"(?P<module>[\w\.]+): "
        r"(?P<message>.+)"
    )
    pattern2 = re.compile(                                                                           # Deuxième pattern regex alternatif
        r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) "
        r"(?P<pid>\d+) "
        r"(?P<level>[A-Z]+) "
        r"(?P<user>\S+) "
        r"(?P<module>[\w\.]+): "
        r"(?P<message>.+)"
    )
    parsed_logs = []                                                                                # Liste pour stocker les logs parsés
    for filepath in filepaths:                                                                      # Parcourir tous les fichiers fournis
        if not os.path.isfile(filepath):                                                            # Vérifier si le fichier existe
            print(f"Warning: Log file {filepath} not found, skipping.")                             # Avertissement si fichier manquant
            continue
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:                          # Ouvrir le fichier en lecture
            for i, line in enumerate(f, start=1):                                                   # Lire ligne par ligne avec numéro
                line = line.strip()                                                                 # Supprimer les espaces inutiles
                match = pattern1.match(line)                                                         # Appliquer le premier pattern regex
                if not match:                                                                       # Si pas de correspondance
                    match = pattern2.match(line)                                                   # Appliquer le deuxième pattern regex
                if match:                                                                           # Si la ligne correspond au format
                    d = match.groupdict()                                                           # Extraire les groupes nommés
                    d['line_number'] = i                                                            # Ajouter le numéro de ligne
                    d['raw_line'] = line                                                            # Ajouter la ligne brute
                    # Data normalization
                    if d['user'] in ['None', '?', '']:
                        d['user'] = 'unknown'
                    d['level'] = d['level'].upper()
                    valid_levels = {"INFO", "WARNING", "ERROR", "CRITICAL", "ALERT", "ALARM", "DEBUG", "NOTICE"}
                    if d['level'] not in valid_levels:
                        d['level'] = 'OTHER'
                    parsed_logs.append(d)                                                           # Ajouter aux logs parsés
    return pd.DataFrame(parsed_logs)                                                                # Retourner un DataFrame des logs parsés

class AnomalyPatternAnalyzer(tk.Tk):                                                                # Classe pour l'interface graphique
    def __init__(self, anomalies, known_patterns, false_positives):                                 # Constructeur principal
        super().__init__()                                                                          # Initialiser la fenêtre Tkinter
        self.title("Anomaly Detection Results")                                                     # Titre de la fenêtre
        self.geometry("1000x700")                                                                   # Taille de la fenêtre
        self.configure(bg="#1e1e2f")                                                              # Couleur de fond

        self.known_patterns = known_patterns                                                        # Stocker les motifs connus
        self.false_positives = false_positives                                                      # Stocker les faux positifs
        self.anomalies = anomalies                                                                  # Stocker les anomalies

        style = ttk.Style(self)                                                                     # Définir le style graphique
        style.theme_use("clam")                                                                     # Utiliser le thème "clam"
        style.configure("Treeview",                                                                 # Personnalisation du tableau
                        background="#2e2e3e",
                        foreground="#dcdcdc",
                        fieldbackground="#2e2e3e",
                        font=("Segoe UI", 10))
        style.map("Treeview",                                                                       # Style de sélection
                  background=[("selected", "#4a90e2")],
                  foreground=[("selected", "white")])
                           
        filter_frame = tk.Frame(self, bg="#1e1e2f")                                               # Cadre pour les filtres
        filter_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(filter_frame, text="Filter by Pattern:", bg="#1e1e2f", fg="white").pack(side=tk.LEFT)                            # Label filtre par motif
        self.pattern_filter_var = tk.StringVar()                                                                                    # Variable pour le filtre de motif
        self.pattern_filter_entry = tk.Entry(filter_frame, textvariable=self.pattern_filter_var)                                    # Champ texte
        self.pattern_filter_entry.pack(side=tk.LEFT, padx=5)
        self.pattern_filter_var.trace_add("write", self.apply_filters)                                                              # Appliquer le filtre en temps réel

        tk.Label(filter_frame, text="Filter by Log Message:", bg="#1e1e2f", fg="white").pack(side=tk.LEFT, padx=(10,0))           # Label filtre message
        self.message_filter_var = tk.StringVar()                                                                                    # Variable pour filtre message
        self.message_filter_entry = tk.Entry(filter_frame, textvariable=self.message_filter_var)                                    # Champ texte
        self.message_filter_entry.pack(side=tk.LEFT, padx=5)
        self.message_filter_var.trace_add("write", self.apply_filters)                                                              # Appliquer le filtre en temps réel

        frame = tk.Frame(self, bg="#1e1e2f")                                                                                      # Cadre principal du tableau
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.tree = ttk.Treeview(frame, columns=("Line", "Pattern", "Log"), show="headings")                                        # Tableau principal
        self.tree.heading("Line", text="Line Number")                                                                               # Titre colonne ligne
        self.tree.heading("Pattern", text="Pattern")                                                                                # Titre colonne motif
        self.tree.heading("Log", text="Log Message")                                                                                # Titre colonne message
        self.tree.column("Line", width=80, anchor="center")                                                                         # Largeur colonne ligne
        self.tree.column("Pattern", width=200, anchor="w")                                                                          # Largeur colonne motif
        self.tree.column("Log", width=700, anchor="w")                                                                              # Largeur colonne message
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)                                                      # Barre de défilement verticale
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=vsb.set)                                                                                 # Lier la scrollbar

        export_frame = tk.Frame(self, bg="#1e1e2f")                                                                               # Cadre pour les boutons d'export
        export_frame.pack(fill=tk.X, padx=10, pady=5)

        export_csv_btn = tk.Button(export_frame, text="Export CSV", command=self.export_csv)                                        # Bouton export CSV
        export_csv_btn.pack(side=tk.LEFT, padx=5)

        export_json_btn = tk.Button(export_frame, text="Export JSON", command=self.export_json)                                     # Bouton export JSON
        export_json_btn.pack(side=tk.LEFT, padx=5)

        self.summary_label = tk.Label(self, text="", bg="#1e1e2f", fg="#dcdcdc", font=("Segoe UI", 12, "bold"))                 # Label résumé
        self.summary_label.pack(pady=5)

        self.filtered_anomalies = anomalies                                                                                         # Initialiser les anomalies filtrées
        self.populate_tree()                                                                                                        # Remplir le tableau

    def apply_filters(self, *args):                                                                                                 # Fonction d’application des filtres
        pattern_filter = self.pattern_filter_var.get().lower()                                                                      # Motif à filtrer
        message_filter = self.message_filter_var.get().lower()                                                                      # Message à filtrer
        self.filtered_anomalies = [                                                                                                 # Appliquer les filtres sur les anomalies
            a for a in self.anomalies
            if pattern_filter in a["pattern"].lower() and message_filter in a["log"].lower()
        ]
        self.populate_tree()                                                                                                        # Mettre à jour le tableau

    def populate_tree(self):                                                                                                        # Remplir le tableau avec les données filtrées
        self.tree.delete(*self.tree.get_children())                                                                                 # Vider l'ancien contenu
        for a in self.filtered_anomalies:                                                                                           # Insérer les anomalies
            self.tree.insert("", "end", values=(a["line_number"], a["pattern"], a["log"]))
        self.summary_label.config(text=f"Total anomalies detected: {len(self.filtered_anomalies)}")                                 # Afficher le total

    def export_csv(self):                                                                                                           # Fonction pour exporter au format CSV
        if not self.filtered_anomalies:                                                                                             # Vérifier s'il y a des anomalies
            messagebox.showinfo("Export CSV", "No anomalies to export.")                                                            # Message si vide
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])                       # Boîte de dialogue
        if file_path:
            df = pd.DataFrame(self.filtered_anomalies)                                                                              # Convertir en DataFrame
            df.to_csv(file_path, index=False)                                                                                       # Exporter
            messagebox.showinfo("Export CSV", f"Anomalies exported to {file_path}")                                                 # Confirmation

    def export_json(self):                                                                                                          # Fonction pour exporter au format JSON
        if not self.filtered_anomalies:                                                                                             # Vérifier s'il y a des anomalies
            messagebox.showinfo("Export JSON", "No anomalies to export.")                                                           # Message si vide
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json")])                    # Boîte de dialogue
        if file_path: 
            with open(file_path, "w", encoding="utf-8") as f:                                                                       # Ouvrir fichier en écriture
                json.dump(self.filtered_anomalies, f, indent=4)                                                                     # Sauvegarder les données JSON
            messagebox.showinfo("Export JSON", f"Anomalies exported to {file_path}")                                                # Confirmation

def detect_anomalies(df, known_patterns, false_positives):                                                                          # Détecter les anomalies dans les logs
    anomalies = []                                                                                                                  # Initialiser la liste d’anomalies
    for _, row in df.iterrows():                                                                                                    # Parcourir chaque ligne du DataFrame
        message = row['message']                                                                                                    # Extraire le message
        if any(re.search(fp, message, re.IGNORECASE) for fp in false_positives): continue                                           # Ignorer les faux positifs
        for pattern in known_patterns:                                                                                              # Parcourir les motifs connus
            if re.search(pattern, message, re.IGNORECASE):                                                                          # Si une correspondance est trouvée
                anomalies.append({                                                                                                  # Ajouter une anomalie détectée
                    "line_number": row['line_number'],
                    "pattern": pattern,
                    "log": row['raw_line']
                })
                break
    return anomalies                                                                                                                # Retourner la liste des anomalies

def main():                                                                                                                         # Fonction principale
    known_patterns = load_json_file(known_anomalies_path, default=[])                                                               # Charger les motifs connus
    false_positives = load_json_file(false_positives_path, default=[])                                                              # Charger les faux positifs

    if len(sys.argv) > 1: log_files = sys.argv[1:]                                                                                  # Récupérer les fichiers passés en argument
    else:
        print("Error: Log file path argument is required.")                                                                         # Message d'erreur si aucun fichier
        sys.exit(1)

    df_logs = parse_logs(log_files)                                                                                                 # Parser les fichiers de log
    if df_logs.empty:                                                                                                               # Vérifier si les logs sont vides
        print("No logs parsed. Exiting.")                                                                                           # Message d'erreur
        sys.exit(1)

    anomalies = detect_anomalies(df_logs, known_patterns, false_positives)                                                          # Détecter les anomalies

    if not anomalies:                                                                                                               # Si aucune anomalie
        print("No anomalies detected.")                                                                                             # Message d'information
    else:
        print(f"Total anomalies detected: {len(anomalies)}")                                                                        # Afficher le nombre d’anomalies
        report_path = os.path.join(base_dir, "anomalies_report.txt")                                                                # Chemin du rapport
        with open(report_path, "w", encoding="utf-8") as report:                                                                    # Sauvegarder dans un fichier texte
            for a in anomalies:
                report.write(f"Line {a['line_number']} | Pattern: {a['pattern']} | Log: {a['log']}\n")
    
        app = AnomalyPatternAnalyzer(anomalies, known_patterns, false_positives)                                                    # Lancer l’interface
        app.mainloop()                                                                                                              # Boucle principale de l'interface

if __name__ == "__main__":                                                                                                          # Exécution directe du script
    main()                                                                                                                          # Appeler la fonction principale
