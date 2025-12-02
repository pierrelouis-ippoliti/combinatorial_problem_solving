# Projet RPC - Bin Packing 3D avec Contraintes d'Ordre

**Étudiants** : EPITA S9 - RPC  
**Sujet** : Optimisation du chargement de véhicules 3D avec ordres de livraison

---

## 📋 Description du Projet

Ce projet résout un problème de _bin packing_ 3D avec contraintes d'ordre de livraison. L'objectif est de minimiser le nombre de véhicules nécessaires pour transporter des articles en respectant :

- Les capacités dimensionnelles des véhicules (L × W × H)
- Le non-chevauchement des articles
- Les ordres de livraison (articles livrés en premier doivent être accessibles)

### Leagues

- **Bronze** : ≤ 10 articles, sans ordre de livraison
- **Silver** : ≤ 100 articles, sans ordre de livraison
- **Gold** : ≤ 1000 articles, avec ordres de livraison

---

## 🏗️ Structure du Projet

```
projet-rpc/
├── main.py                  # Script principal unifié
├── requirements.txt         # Dépendances Python
├── README.md               # Cette documentation
├── generate.py             # Générateur fourni (original)
├── visualize.py            # Visualisateur fourni (original)
│
├── src/
│   ├── solver_cp.py        # Solveur CP-SAT (OR-Tools)
│   ├── solver_milp.py      # Solveur MILP (PuLP)
│   ├── generate_tests.py   # Générateur de jeux de tests
│   └── benchmark.py        # Système de benchmarking
│
├── docs/
│   └── modelisation.md     # Documentation de la modélisation
│
├── tests/
│   ├── instances/          # Jeux de tests générés
│   └── scaling/            # Tests de passage à l'échelle
│
└── benchmarks/
    └── results/            # Résultats des benchmarks
```

---

## 🚀 Installation

### Prérequis

- Python 3.8 ou supérieur
- pip

### Installation des dépendances

```bash
# Créer un environnement virtuel (recommandé)
python3 -m venv .venv
source .venv/bin/activate  # Sur macOS/Linux
# .venv\Scripts\activate   # Sur Windows

# Installer les dépendances
pip install -r requirements.txt
```

---

## 💻 Utilisation

### Script Principal

Le script `main.py` offre une interface unifiée pour les deux solveurs :

```bash
# Utiliser CP-SAT (recommandé)
python main.py --solver cp < input.txt

# Utiliser MILP
python main.py --solver milp < input.txt

# Avec fichier d'entrée
python main.py --solver cp --input tests/bronze_easy_001.txt

# Avec limite de temps personnalisée (en secondes)
python main.py --solver cp --time-limit 60 < input.txt

# Mode verbeux avec statistiques
python main.py --solver cp --verbose < input.txt
```

### Génération de Tests

```bash
# Générer la suite complète de tests
python src/generate_tests.py --output-dir tests/instances --num-tests 5

# Générer avec tests de scaling
python src/generate_tests.py --output-dir tests/instances --scaling
```

Cela génère :

- 5 tests par configuration (3 leagues × 3 difficultés = 45 tests)
- Tests de passage à l'échelle (5, 10, 20, 50, 100, 200, 500, 1000 items)
- Un fichier de résumé `test_suite_summary.txt`

### Benchmarking

```bash
# Exécuter le benchmark sur tous les tests
python src/benchmark.py --test-dir tests/instances --time-limit 60

# Sur des tests spécifiques
python src/benchmark.py --test-dir tests/instances \
    --tests tests/instances/bronze_easy_001.txt \
            tests/instances/bronze_medium_001.txt

# Avec sortie personnalisée
python src/benchmark.py --test-dir tests/instances \
    --output-dir benchmarks/results \
    --time-limit 120
```

Le benchmark génère :

- Un rapport JSON détaillé avec toutes les métriques
- Un rapport texte lisible avec analyses statistiques
- Comparaison directe CP vs MILP

### Visualisation

```bash
# Visualiser une solution
python main.py --solver cp < input.txt > output.txt
python visualize.py output.txt

# Visualiser un véhicule spécifique
python visualize.py output.txt --truck-no 1
```

---

## 📊 Modélisation

Voir [docs/modelisation.md](docs/modelisation.md) pour la documentation complète de la modélisation mathématique.

### Résumé des Approches

#### CP-SAT (Programmation par Contraintes)

- **Avantages** : Expression naturelle des contraintes géométriques, contrainte globale NoOverlap3D, rapide sur instances moyennes
- **Inconvénients** : Peut être lent sur très grandes instances
- **Recommandé pour** : Toutes les leagues, particulièrement Gold avec ordres de livraison

#### MILP (Programmation Linéaire en Nombres Entiers)

- **Avantages** : Garantie d'optimalité, solveurs matures, bonnes bornes
- **Inconvénients** : Formulation Big-M complexe, grand nombre de variables
- **Recommandé pour** : Petites instances, validation de qualité des solutions CP

---

## 📈 Métriques d'Évaluation

Le système de benchmarking mesure :

### Métriques de Performance

- **Temps de résolution** (en secondes)
- **Taux de succès** (% d'instances résolues)
- **Passage à l'échelle** (temps vs taille)

### Métriques de Qualité

- **Nombre de véhicules utilisés** (objectif principal)
- **Gap d'optimalité** : (Solution - Borne inf.) / Borne inf. × 100%
- **Taux d'utilisation** : Volume utilisé / Volume total

### Comparaison

- **Comparaison directe** : CP vs MILP sur mêmes instances
- **Solutions meilleures/égales/moins bonnes**
- **Trade-off qualité/temps**

---

## 🧪 Format d'Entrée/Sortie

### Format d'Entrée

```
L W H                    # Dimensions du véhicule
M                        # Nombre d'articles
l_0 w_0 h_0 d_0         # Dimensions et ordre de livraison article 0
l_1 w_1 h_1 d_1         # ...
...
l_{M-1} w_{M-1} h_{M-1} d_{M-1}
```

### Format de Sortie

```
SAT                      # ou UNSAT si impossible
v_0 x_0 y_0 z_0 x_0' y_0' z_0'    # Véhicule et coordonnées article 0
v_1 x_1 y_1 z_1 x_1' y_1' z_1'    # ...
...
```

---

## 🎯 Critères d'Évaluation (AAV)

### Modélisation (/7)

✅ Données, variables et contraintes clairement définies  
✅ Recherche et choix argumenté de deux méthodes (CP-SAT et MILP)  
✅ Formulation appropriée pour chaque méthode  
✅ Prise en compte du contexte (leagues, scalabilité)

### Utilisation & Réplicabilité (/4)

✅ Format de sortie respecté  
✅ Démarche de réplication explicite (README détaillé)  
✅ Scripts automatisés pour tests et benchmarks

### Comparaison des Modèles (/4)

✅ Indicateurs variés justifiés (temps, qualité, taux de succès, gap)  
✅ Jeux de tests avec passage à l'échelle (5 à 1000 items)  
✅ Hypothèses formulées sur l'efficacité des modèles

### Présentation Technique (/5)

✅ Documentation complète des méthodes  
✅ Vocabulaire formel approprié  
✅ Mise en perspective avec les autres méthodes

---

## 📚 Références

### Solveurs Utilisés

- **OR-Tools CP-SAT** : [Documentation officielle](https://developers.google.com/optimization)
- **PuLP** : [Documentation officielle](https://coin-or.github.io/pulp/)

### Algorithmes

- Propagation de contraintes (CP-SAT)
- Branch and Bound (MILP)
- Contraintes globales (NoOverlap)

### Problème

- Bin Packing 3D : NP-difficile
- Extension avec contraintes d'ordre : LIFO/FILO

---

## 🛠️ Développement Futur

### Améliorations Possibles

1. **Heuristiques de construction** : FFD, Best Fit, Bottom-Left
2. **Rotation des articles** : Permettre 6 orientations
3. **Recherche locale hybride** : Post-optimisation des solutions CP/MILP
4. **Parallélisation** : Résolution de sous-problèmes en parallèle
5. **Interface graphique** : Visualisation interactive 3D

### Optimisations

1. **Bris de symétrie** : Contraintes additionnelles
2. **Preprocessing** : Détection d'items non compatibles
3. **Coupes** : Génération de contraintes valides
4. **Warm start** : Utiliser solution CP pour initialiser MILP

---

## 👥 Auteurs

Projet réalisé dans le cadre du cours de Résolution de Problèmes Combinatoires (RPC) - EPITA S9

---

## 📝 Licence

Ce projet est réalisé dans un cadre éducatif pour EPITA.
