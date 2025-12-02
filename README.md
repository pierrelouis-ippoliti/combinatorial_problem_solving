# Projet RPC - Bin Packing 3D avec Contraintes d'Ordre de Livraison

**EPITA S9 - Résolution de Problèmes sous Contraintes**

## Description

Résolution du problème de bin packing 3D avec contraintes d'ordre de livraison.

Le projet implémente deux approches conformes au sujet :

1. **Solveur générique** : CP-SAT (Programmation par Contraintes avec OR-Tools)
2. **Approche ad-hoc** : Heuristiques First Fit Decreasing + Recherche locale  
   → Implémentation manuelle **sans bibliothèque externe**

## Installation

```bash
# Créer l'environnement virtuel et installer les dépendances
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Structure du Projet

```
projet-rpc/
├── src/                      # Code source
│   ├── common.py            # Classes partagées (Item, Vehicle, Solution)
│   ├── solver_cp.py         # Solveur générique CP-SAT
│   ├── solver_adhoc.py      # Approche ad-hoc (sans lib externe)
│   ├── generate_tests.py   # Générateur de tests
│   ├── benchmark.py         # Système de benchmark
│   ├── validate_solution.py # Validateur de solutions
│   └── visualize.py         # Visualiseur SVG
├── tests/                    # Tests et données
│   ├── samples/             # Exemples (input.sample, output.sample)
│   ├── instances/           # Instances de test générées
│   ├── outputs/             # Sorties générées
│   └── demo/                # Démo santa
├── docs/                     # Documentation complète
│   ├── modelisation.md      # Modélisation mathématique
│   ├── techniques_theoriques.md  # Fiches théoriques
│   ├── guide_soutenance.md  # Guide de présentation
│   └── README_PROJET.md     # Documentation détaillée
├── benchmarks/              # Résultats de benchmarks
├── main.py                  # Interface unifiée
├── Makefile                 # Commandes automatisées
└── quickstart.sh            # Script de démarrage interactif
```

## Utilisation

### Tests rapides

```bash
# Tester avec CP-SAT (solveur générique)
python main.py --solver cp --input tests/samples/input.sample

# Tester avec approche ad-hoc (implémentation manuelle)
python main.py --solver adhoc --input tests/samples/input.sample

# Mode verbeux
python main.py --solver cp --input tests/samples/input.sample --verbose
```

### Avec stdin

```bash
cat tests/samples/input.sample | python main.py --solver cp
```

### Démonstration complète

```bash
make demo  # Teste les deux approches + visualisation
```

## Commandes Make

```bash
make help              # Affiche toutes les commandes
make install           # Installe les dépendances
make test-sample       # Teste avec input.sample
make generate          # Génère les jeux de tests
make benchmark         # Lance le benchmark complet
make benchmark-quick   # Benchmark rapide (bronze uniquement)
make demo              # Démonstration complète
make clean             # Nettoie les fichiers temporaires
make stats             # Affiche les statistiques du projet
```

## Outils Supplémentaires

```bash
# Générer les instances de test
python src/generate_tests.py --output-dir tests/instances --num-tests 5

# Comparer CP-SAT vs Ad-hoc
python src/benchmark.py --test-dir tests/instances --time-limit 30

# Valider une solution
python src/validate_solution.py tests/samples/input.sample solution.txt

# Visualiser une solution
python src/visualize.py solution.txt
```

## Documentation

- **[docs/modelisation.md](docs/modelisation.md)** : Modélisation mathématique complète des deux approches
- **[docs/techniques_theoriques.md](docs/techniques_theoriques.md)** : Fiches théoriques pour la présentation orale
- **[docs/guide_soutenance.md](docs/guide_soutenance.md)** : Guide pour la soutenance (structure 30 min)
- **[docs/README_PROJET.md](docs/README_PROJET.md)** : Documentation technique détaillée

## Format d'Entrée/Sortie

### Entrée

```
L W H          # Dimensions du véhicule
M              # Nombre d'articles
l w h d        # Pour chaque article : longueur, largeur, hauteur, ordre de livraison (-1 si aucun)
...
```

### Sortie

```
SAT            # ou UNSAT
v x0 y0 z0 x1 y1 z1    # Pour chaque article : véhicule, coordonnées min et max
...
```

## Approches Implémentées

### 1. CP-SAT (Solveur Générique)

- Bibliothèque : OR-Tools (Google)
- Contraintes globales : NoOverlap3D
- Optimisation : Minimisation du nombre de véhicules
- Propagation de contraintes + recherche arborescente

### 2. Approche Ad-hoc (Implémentation Manuelle)

- **Phase 1** : Heuristique constructive First Fit Decreasing (FFD)
  - Tri des articles par volume décroissant
  - Placement dans le premier véhicule possible
- **Phase 2** : Recherche locale
  - Voisinage : Move (déplacement d'articles entre véhicules)
  - Objectif : Réduction du nombre de véhicules
- **Sans bibliothèque externe** : Uniquement bibliothèques Python standard

## Tests

Le projet inclut :

- Exemples du sujet : `tests/samples/`
- Tests générés automatiquement : `tests/instances/`
  - Bronze (≤10 articles)
  - Silver (≤100 articles)
  - Gold (≤1000 articles)

## 👥 Auteur

Projet réalisé dans le cadre du cours RPC - EPITA S9

## 📄 Licence

Projet académique - EPITA 2025
