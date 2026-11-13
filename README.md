# Odoo Log Intelligence

## Analyse intelligente, explicable et exploratoire des journaux Odoo

Ce projet propose une plateforme Python d'analyse de journaux Odoo destinée à transformer des traces techniques volumineuses en informations lisibles : anomalies, événements rares, utilisateurs à forte activité, regroupements de messages et tendances temporelles.

L'objectif n'est pas de remplacer l'expertise humaine par une « boîte noire », mais de construire un **support d'investigation** combinant :

- des règles déterministes, faciles à expliquer ;
- des méthodes d'apprentissage non supervisé, capables de révéler des comportements inconnus ;
- des visualisations pour relier les résultats statistiques aux événements réels du journal ;
- des exports CSV, JSON et texte pour permettre une analyse reproductible.

> **Statut scientifique :** prototype de recherche appliquée et démonstrateur. Les scores produits sont des indicateurs de priorité d'investigation, et non une preuve automatique d'incident.

## Pourquoi ce projet ?

Les journaux applicatifs contiennent souvent plusieurs signaux mélangés : niveaux `INFO`, `WARNING` et `ERROR`, utilisateurs, modules, requêtes HTTP, erreurs de connexion et traces répétitives. Une lecture ligne par ligne devient rapidement coûteuse et laisse passer les relations entre événements.

Le projet étudie donc la question suivante :

> **Comment combiner l'analyse sémantique des messages, la structure des événements et leur temporalité pour repérer les comportements inhabituels dans des logs Odoo ?**

La réponse proposée est volontairement hybride :

1. **détecter ce qui est déjà connu** grâce à des motifs ;
2. **regrouper ce qui se ressemble** grâce à TF-IDF et K-Means ;
3. **isoler les observations atypiques** grâce à Isolation Forest ;
4. **interpréter l'activité** par utilisateur, niveau et fenêtre temporelle ;
5. **présenter les résultats** dans une interface graphique et des visualisations 2D/3D.

## Vue d'ensemble du pipeline

```mermaid
flowchart LR
    A[odoo.log] --> B[Parsing des lignes]
    B --> C[Champs structurés<br/>date · niveau · utilisateur · module]
    C --> D1[Motifs connus]
    C --> D2[TF-IDF + K-Means]
    C --> D3[Isolation Forest]
    C --> D4[Scoring utilisateur]
    C --> D5[Agrégation temporelle<br/>+ régression]
    D1 --> E[Rapports CSV / JSON / TXT]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    E --> F[Interface Tkinter]
    E --> G[Visualisations PCA 2D / 3D]
```

## Méthodes étudiées

### 1. Détection par motifs connus

L'analyseur de motifs compare les messages à un catalogue d'expressions régulières stocké dans `known_anomalies.json`. Cette approche est particulièrement adaptée aux signatures déjà documentées : échec de connexion, erreur de registre, authentification refusée, clé manquante, etc.

**Atout scientifique :** forte interprétabilité. Chaque alerte peut être reliée à un motif précis.

**Limite :** elle ne peut pas découvrir une anomalie dont la signature n'a pas été déclarée.

### 2. TF-IDF et K-Means

Les messages sont nettoyés, lemmatisés puis transformés en vecteurs TF-IDF. Plusieurs valeurs de `k` sont comparées avec le score de silhouette ; le meilleur regroupement est ensuite conservé.

Pour un message \(x_i\), le score d'écart utilisé par le prototype est fondé sur la distance au centroïde le plus proche :

```text
écart(xᵢ) = min distance(xᵢ, centroïdeⱼ)
```

Ce score est normalisé entre 0 et 1, puis un poids de sévérité est associé au niveau du log (`ERROR`, `WARNING`, `INFO`, etc.).

**Interprétation :** un message éloigné des groupes dominants est prioritaire pour inspection.

**Attention :** une distance élevée signifie « différent du corpus », pas nécessairement « malveillant » ou « incorrect ».

### 3. Isolation Forest

Isolation Forest travaille sur des variables structurées comme l'heure, le niveau, le module et la longueur du message. L'idée est qu'une observation inhabituelle est isolée plus rapidement dans un ensemble d'arbres aléatoires.

La configuration actuelle utilise notamment :

- `n_estimators=200` ;
- `contamination=0.05` ;
- `random_state=42`.

La contamination de 5 % impose une hypothèse forte : environ 5 % des observations seraient atypiques. Cette valeur est utile pour un premier protocole expérimental, mais elle doit être calibrée sur des données annotées.

### 4. Score d'événement et score utilisateur

Le module de scoring agrège la fréquence d'un message et la gravité de son niveau. Une activité utilisateur élevée ou concentrée sur des événements sévères devient ainsi plus visible.

```text
score(message) = occurrence(message) × poids(niveau)
```

La visualisation hiérarchique permet de passer d'un utilisateur à ses niveaux de logs, puis aux messages responsables du score.

### 5. Analyse temporelle et régression

Les logs sont agrégés par fenêtres temporelles afin d'étudier le nombre d'erreurs, l'activité globale, les modules et certaines variables système. Une régression linéaire fournit une tendance de référence ; les fenêtres dont les résidus sont exceptionnellement élevés sont signalées.

Cette méthode répond à une question différente des précédentes :

> **Le volume observé est-il cohérent avec le comportement temporel habituel du système ?**

## Figures et lecture scientifique

Les captures d'écran du projet illustrent trois niveaux complémentaires d'interprétation :

| Figure | Ce qu'elle montre | Question de recherche |
|---|---|---|
| Résultats d'anomalies | lignes suspectes, motifs, filtres et exports | Quels événements doivent être vérifiés en premier ? |
| Score par utilisateur | hiérarchie utilisateur → niveau → message | Qui concentre les événements à risque ? |
| Clusters PCA 2D/3D | proximité sémantique et score d'anomalie | Les événements atypiques forment-ils des groupes distincts ? |

### Lecture d'une projection PCA

```mermaid
flowchart TB
    A[Messages bruts] --> B[Nettoyage et lemmatisation]
    B --> C[Vecteurs TF-IDF]
    C --> D[Clusters K-Means]
    C --> E[PCA : réduction en 2 ou 3 dimensions]
    D --> F[Couleur = groupe ou niveau]
    E --> G[Position = proximité sémantique]
    F --> H[Interprétation conjointe]
    G --> H
    H --> I[Inspection du message original]
```

Une projection PCA est une **carte de lecture**, pas une preuve de séparation parfaite : elle conserve seulement une partie de l'information initiale. Un point éloigné peut correspondre à une véritable anomalie, à un nouveau type fonctionnel de message, ou simplement à une faiblesse du prétraitement.

### Graphiques issus des résultats du dépôt

Les figures suivantes sont générées à partir des fichiers produits par l'analyse K-Means présents dans le dépôt. Elles donnent une lecture complémentaire aux captures de l'interface : volume des clusters, composition des anomalies et composants Odoo les plus fréquents.

<p align="center">
  <img src="docs/figures/cluster_distribution.svg" alt="Distribution des événements par cluster" width="760">
</p>

<p align="center">
  <img src="docs/figures/anomalies_by_level.svg" alt="Anomalies détectées par niveau de journal" width="760">
</p>

<p align="center">
  <img src="docs/figures/top_log_components.svg" alt="Composants Odoo les plus représentés" width="760">
</p>

Ces graphiques sont descriptifs : ils résument le corpus analysé et ne doivent pas être interprétés comme une évaluation de performance. Pour mesurer la qualité de détection, il faut disposer d'annotations de référence et calculer des métriques telles que la précision, le rappel et le F1-score.

### Principe de triangulation

```mermaid
quadrantChart
    title Priorisation d'une observation
    x-axis "Peu différente du comportement habituel" --> "Très différente"
    y-axis "Faible gravité" --> "Forte gravité"
    quadrant-1 "Priorité élevée"
    quadrant-2 "Surveiller"
    quadrant-3 "Contexte normal"
    quadrant-4 "Vérifier le contexte"
```

La décision d'investigation devrait croiser au minimum :

- l'écart statistique ;
- le niveau de gravité ;
- la répétition et la temporalité ;
- le contexte utilisateur/module ;
- le message original.

## Architecture du dépôt

```text
PFE/
└── GUI analyzer b comentsv2/
    └── GUI analyzer/
        ├── gui_runner.py                 # Interface Tkinter
        ├── Run_GUI_Interface.bat         # Lancement Windows
        └── log_analyser/
            ├── Analyzer_pattern/         # Motifs connus
            ├── Analyzer_Cluster/         # Exploration par utilisateur/niveau
            ├── Analyzer_tokens/          # Analyse de tokens et graphiques
            ├── User_Event_Count/         # Score par utilisateur
            ├── Log_Event_Insight/        # PCA 2D et voisinage
            ├── Analyze_ML_Kmeans/        # TF-IDF, K-Means, scores
            ├── Analyzer_ML_regress/      # Agrégation et régression temporelle
            └── ML_Isolation_Forest/      # Détection d'observations atypiques
```

## Installation et lancement

Le projet est actuellement organisé comme une application Python expérimentale. Depuis le dossier de l'interface :

```bash
cd "PFE/GUI analyzer b comentsv2/GUI analyzer"
python gui_runner.py
```

Sous Windows :

```bat
Run_GUI_Interface.bat
```

Les analyseurs peuvent également être lancés séparément :

```bash
python log_analyser/Analyzer_pattern/analyzer_pattern.py chemin/vers/odoo.log
python log_analyser/User_Event_Count/user_event_score.py chemin/vers/odoo.log
python log_analyser/Analyze_ML_Kmeans/main.py chemin/vers/odoo.log
python log_analyser/Analyzer_ML_regress/main.py chemin/vers/odoo.log
python log_analyser/ML_Isolation_Forest/main.py chemin/vers/odoo.log
```

Les dépendances principales sont Python, pandas, NumPy, scikit-learn, NLTK, Matplotlib, Seaborn, Plotly et SciPy. Certaines versions du prototype tentent d'installer dynamiquement des modules ; pour une utilisation scientifique, il est préférable de créer un environnement virtuel et de figer les versions.

## Sorties produites

Selon l'analyseur utilisé, les résultats peuvent inclure :

- `anomalies.csv` et `anomalies_detected.csv` ;
- `clustered_logs.csv` ;
- `cluster_summary.csv` ;
- `anomalies_report.txt` ;
- exports CSV/JSON depuis l'interface ;
- visualisations de clusters, de scores et de tendances temporelles ;
- modèle sérialisé Isolation Forest.

## Ce que les limites permettent d'apprendre

Les limites actuelles ne diminuent pas l'intérêt du projet : elles définissent précisément les prochaines expériences nécessaires.

### Reproductibilité

L'absence de manifeste de dépendances versionné et l'installation dynamique rendent les résultats sensibles à l'environnement. Cela montre qu'une contribution scientifique ne se limite pas à un modèle : elle doit aussi fournir un protocole, des versions et des graines aléatoires reproductibles.

**Leçon :** ajouter `requirements.txt` ou `pyproject.toml`, une configuration centralisée et un jeu de données de référence.

### Qualité des données

Les parseurs supposent un format de log relativement régulier. Les traces multi-lignes, les stack traces et les variations de format peuvent être ignorées ou mal découpées.

**Leçon :** mesurer le taux de parsing réussi et conserver les lignes rejetées pour audit.

### Absence de vérité terrain

Sans annotations expertes, il est impossible d'affirmer qu'un seuil produit un bon rappel ou peu de faux positifs. Le score de silhouette évalue la géométrie des clusters, pas leur pertinence opérationnelle.

**Leçon :** constituer un corpus annoté et rapporter précision, rappel, F1, taux de faux positifs et délai de détection.

### Seuils et scores non calibrés

Les seuils `0.7`, le percentile de 5 % et les poids de sévérité sont des choix heuristiques. Ils sont utiles pour explorer, mais ne constituent pas encore une calibration statistique.

**Leçon :** apprendre les seuils sur une période de validation et tester leur stabilité sur d'autres périodes ou installations Odoo.

### Encodage des variables catégorielles

Encoder directement les niveaux ou modules par des nombres peut créer une fausse notion de distance entre catégories.

**Leçon :** comparer one-hot encoding, représentations textuelles, embeddings et modèles adaptés aux variables catégorielles.

### Risque de confusion entre nouveauté et anomalie

Un message rare peut être parfaitement légitime : déploiement d'un nouveau module, migration, opération administrative ou fonctionnalité rarement utilisée.

**Leçon :** présenter les résultats comme des alertes à expliquer, avec leur contexte, et non comme des verdicts automatiques.

## Feuille de route de recherche

1. Unifier tous les parseurs autour d'un schéma d'événement commun.
2. Ajouter un environnement reproductible et des tests de parsing.
3. Séparer clairement entraînement, validation et inférence.
4. Évaluer les méthodes sur des scénarios normaux et annotés.
5. Comparer K-Means, DBSCAN/HDBSCAN, Local Outlier Factor et autoencodeur.
6. Utiliser une séparation chronologique pour l'évaluation temporelle.
7. Ajouter une explication locale : mots importants, centroïde voisin, variables responsables du score.
8. Recharger les modèles et vectoriseurs sauvegardés pour analyser de nouveaux logs.
9. Consolider les résultats dans un schéma unique événement → score → justification.
10. Évaluer la robustesse sur plusieurs versions et configurations Odoo.

## Conclusion

Ce projet constitue une base crédible pour une étude de **détection hybride d'anomalies dans les journaux applicatifs**. Sa valeur scientifique réside dans la confrontation de plusieurs niveaux d'analyse : règles explicables, similarité textuelle, isolation statistique, temporalité et comportement utilisateur.

La prochaine étape n'est pas d'ajouter davantage de modèles, mais de **mesurer, comparer et reproduire** : quelles alertes sont réellement utiles, dans quels contextes, avec quel coût en faux positifs, et comment l'analyste peut-il comprendre chaque décision ?

## Licence

Aucune licence explicite n'est actuellement déclarée dans le dépôt. Ajouter une licence avant toute redistribution publique.
