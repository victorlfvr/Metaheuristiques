# Projet d'optimisation : Problème du Sac à Dos

Ce projet a été réalisé dans le cadre du cours d'optimisation dispensé par le **Professeur Stéphane Bonnevay**. Il implémente plusieurs algorithmes d'optimisation pour résoudre le problème du sac à dos, un problème classique en optimisation combinatoire.

### Commandes pour exécuter les différentes méthodes

Pour la modification des différents paramètres il faut les modifier dans le fichier `Main.py`.

```bash

# Exécuter la méthode de descente (Hill Climbing)
python src/main.py --file Data/instance.kna --hill

# Exécuter le recuit simulé
python src/main.py --file Data/instance.kna --recuit

# Exécuter la méthode taboue
python src/main.py --file Data/instance.kna --tabou

# Exécuter l'algorithme génétique avec paramètres par défaut
python src/main.py --file Data/instance.kna --genetic
```

### Arborescence du projet

Dans le dossier `Docs` on retrouvera le compte rendu du projet

```
📁 Projet_Metaheuristiques/
│── 📁 Data/                  # Contient les fichiers .kna
│── 📁 Docs/                  # Documentation du projet
│── 📁 Dump/                  # Fichiers de résultats (CSV)
│   │── results_recuit.csv
│   │── results_tabou.csv
│── 📁 src/                   # Code source du projet
│   │── genetic.py
│   │── Hill_Climbing.py
│   │── main.py
│   │── recuit_simule.py
│   │── tabou.py
│   │── utils.py
│── 📜 Projet_Knapsack.pdf    # Fichier PDF du projet
│── 📜 README.md              # Fichier README avec les instructions
```

---

### Auteurs

- **Larzul Julien**
- **Lefevre Victor**

---
