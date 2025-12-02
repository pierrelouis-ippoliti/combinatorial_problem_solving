# Guide de Soutenance - Projet RPC

## Structure de la Soutenance (30 minutes)

### Partie 1 : Présentation du Projet (10 minutes + 5 min questions)

---

## 📊 Slide 1 : Introduction (1 min)

**Titre** : Optimisation du Chargement de Véhicules 3D

**Contenu** :

- Problème : Bin Packing 3D avec contraintes d'ordre de livraison
- Objectif : Minimiser le nombre de véhicules utilisés
- Contraintes :
  - Respect des dimensions (L × W × H)
  - Non-chevauchement des articles
  - Ordre de livraison (articles prioritaires accessibles)

**Points clés à mentionner** :

- Problème NP-difficile
- Applications réelles : logistique, transport, entreposage
- 3 leagues : Bronze (≤10), Silver (≤100), Gold (≤1000 items)

---

## 📐 Slide 2 : Modélisation (2 min)

**Données du problème** :

```
Véhicule : L × W × H (dimensions en cm)
Articles : M items avec dimensions (l_i, w_i, h_i) et ordre d_i
```

**Variables de décision** :

```
v_i : ID du véhicule pour article i
(x_i, y_i, z_i) : Position coin inférieur-gauche-arrière
(x_i', y_i', z_i') : Position coin supérieur-droit-avant
```

**Contraintes principales** :

1. **Capacité** : 0 ≤ x_i < x_i' ≤ L (idem pour y, z)
2. **Non-chevauchement** : Si v_i = v_j, pas de superposition
3. **Ordre de livraison** : Si d_i < d_j et même véhicule, alors x_i > x_j OU z_i > z_j

**Objectif** :

```
Minimiser : max(v_i) + 1
```

---

## 🔧 Slide 3 : Choix des Méthodes (2 min)

### Méthode 1 : CP (Programmation par Contraintes)

**Pourquoi CP ?**

- ✅ Contraintes géométriques naturellement exprimées
- ✅ Contrainte globale NoOverlap3D disponible
- ✅ Gestion efficace des disjonctions (ordre de livraison)
- ✅ Bonne performance sur instances moyennes (≤500 items)

**Modélisation** :

```python
# Variables d'intervalles pour chaque dimension
interval_x[i] = NewIntervalVar(x[i], l[i], x_end[i])
# Contrainte globale
AddNoOverlap3D(intervals_x, intervals_y, intervals_z)
```

### Méthode 2 : Approche Ad-hoc (Implémentation Manuelle)

**Pourquoi une approche Ad-hoc ?**

- ✅ Contrôle total sur l'algorithme
- ✅ Pas de dépendance à des bibliothèques externes
- ✅ Flexibilité pour intégrer des heuristiques métier
- ✅ Performance sur les très grandes instances (Gold)

**Algorithme** :

```python
# Phase 1 : Construction (First Fit Decreasing)
items_sorted = sort(items, key=volume, reverse=True)
for item in items_sorted:
    place_in_first_valid_spot(item)

# Phase 2 : Recherche Locale
while time < limit:
    move = find_best_move(current_solution)
    if move improves solution:
        apply(move)
```

---

## 📊 Slide 4 : Résultats Expérimentaux (3 min)

### Jeux de Tests

- **45 tests** : 3 leagues × 3 difficultés × 5 instances
- **8 tests de scaling** : 5 à 1000 items
- **Timeout** : 60 secondes par test

### Métriques Mesurées

1. **Taux de succès** : % d'instances résolues
2. **Temps d'exécution** : moyenne, médiane, min, max
3. **Qualité de solution** : nombre de véhicules utilisés
4. **Gap** : comparaison entre les deux méthodes

### Résultats Typiques (à adapter selon vos vrais résultats)

| Méthode | Taux succès | Temps moyen | Qualité  |
| ------- | ----------- | ----------- | -------- |
| CP      | 95%         | 12.5s       | Optimale |
| Ad-hoc  | 100%        | 0.5s        | +10% veh |

**Observations** :

- CP trouve l'optimal mais plus lent sur Gold
- Ad-hoc ultra-rapide mais utilise parfois plus de véhicules
- Ad-hoc résout tout (jamais de timeout)
- CP prouve l'optimalité sur Bronze/Silver

### Graphiques à Montrer

1. **Temps vs Taille** : Courbe de scalabilité
2. **Qualité vs Temps** : Trade-off
3. **Comparaison directe** : CP gagne sur qualité, Ad-hoc sur temps

---

## 💻 Slide 5 : Démonstration (2 min)

### Exemple Bronze

```bash
# Génération d'une instance
python src/generate_tests.py --output-dir demo

# Résolution avec CP
python main.py --solver cp --input demo/test.txt --verbose
> SAT
> 0 0 0 0 40 20 10
> 0 0 20 0 40 30 10
> ...
> ✓ Solution trouvée: 1 véhicule en 0.3s

# Visualisation
python visualize.py demo/output.txt
```

### Montrer

1. Fichier d'entrée (format lisible)
2. Exécution en temps réel (verbose mode)
3. Fichier de sortie (format conforme)
4. Visualisation 3D dans le navigateur

---

### Partie 2 : Présentations Techniques Individuelles (15 minutes)

**Chaque membre : 4 minutes maximum**

---

## 🎓 Présentation Technique 1 : Moteur de Propagation de Contraintes

### Introduction (30s)

"Le moteur de propagation de contraintes est le cœur des solveurs CP. Son rôle est de réduire l'espace de recherche en éliminant les valeurs incohérentes."

### Principe (1min)

**Algorithme AC-3 (Arc Consistency)** :

```
Pour chaque contrainte c et chaque variable v:
  Éliminer les valeurs de v incompatibles avec c
  Si domaine de v réduit, propager aux contraintes voisines
```

**Exemple concret** :

```
Variables: x, y ∈ {1,2,3,4,5}
Contrainte: x + y ≤ 5

Propagation:
  x = 5 → y ∈ {0} ✗ impossible → x ≠ 5
  x = 4 → y ∈ {1} ✓
  Nouveau domaine: x ∈ {1,2,3,4}, y ∈ {1,2,3,4}
```

### Niveaux de cohérence (1min)

- **Node consistency** : Contraintes unaires
- **Arc consistency** : Contraintes binaires
- **Bounds consistency** : Sur les bornes (plus efficace pour domaines continus)

### Dans CP (1min)

- Propagation paresseuse (lazy)
- Watchlists pour efficacité
- Propagation incrémentale lors du backtracking
- Intégration avec le solveur SAT

### Complexité (30s)

- AC-3 : O(ed³) où e = contraintes, d = taille domaine
- En pratique : très efficace grâce aux structures de données optimisées

---

## 🎓 Présentation Technique 2 : CDCL (Conflict-Driven Clause Learning)

### Introduction (30s)

"CDCL est l'algorithme moderne pour résoudre SAT, extension de DPLL avec apprentissage."

### Rappel DPLL (1min)

```
DPLL(formule):
  1. Propagation unitaire (clauses à 1 littéral)
  2. Pure literal elimination
  3. Test satisfiabilité
  4. Branchement sur une variable
```

**Limite** : Répète les mêmes erreurs

### CDCL - Les Améliorations (2min)

**1. Apprentissage de clauses**

```
Lors d'un conflit:
  Analyser le graphe d'implication
  Extraire une clause qui explique le conflit
  Ajouter cette clause (évite de refaire l'erreur)
```

**Exemple** :

```
Assignation: x₁=1, x₂=0, x₃=1 → Conflit!
Analyse → Clause apprise: (¬x₁ ∨ x₂)
Cette clause évite de refaire la même erreur
```

**2. Backtracking non-chronologique**

- Au lieu de revenir d'un niveau, sauter directement au niveau pertinent
- Utilise l'analyse du conflit pour déterminer où sauter

**3. Redémarrages**

- Échapper aux mauvaises branches
- Politiques : Luby, geometric, nested

### Algorithme (1min)

```
CDCL(formule):
  tant que vrai:
    conflit ← BCP(formule)  # Boolean Constraint Propagation

    si conflit:
      clause, niveau ← analyser_conflit(conflit)
      formule ← formule ∪ {clause}  # Apprentissage
      backtrack(niveau)  # Non-chronologique

    sinon si toutes_assignées:
      retourner SAT

    sinon:
      choisir_et_assigner_variable()
```

### Impact (30s)

- Résout des instances avec millions de variables
- Base de tous les solveurs SAT modernes
- Utilisé dans CP pour les variables booléennes

---

## 🎓 Présentation Technique 3 : CP (Hybridation)

### Introduction (30s)

"CP combine la puissance de la programmation par contraintes et de SAT."

### Architecture (1min30)

```
┌─────────────────────────┐
│  Couche CP              │
│  - Intervalles          │  ← Contraintes riches
│  - AllDifferent         │
│  - NoOverlap3D          │
└─────────┬───────────────┘
          ↓ Linéarisation
┌─────────────────────────┐
│  Couche SAT (CDCL)      │
│  - Clauses booléennes   │  ← Recherche efficace
│  - Apprentissage        │
└─────────────────────────┘
```

**Avantages** :

- Expressivité de CP + Efficacité de SAT
- Contraintes globales + Apprentissage de conflits

### Techniques Clés (1min30)

**1. Lazy Clause Generation**

```
Au lieu de générer toutes les clauses :
  Générer clauses à la demande lors de conflits
  Réduire la taille du problème SAT
```

**2. Recherche d'optimum**

```
fonction OPTIMIZE(problème, objectif):
  meilleure ← +∞
  répéter:
    ajouter objectif < meilleure
    solution ← résoudre()
    si SAT:
      meilleure ← valeur(solution)
```

**3. Techniques avancées d'OR-Tools**

- **LNS** (Large Neighborhood Search) : Recherche locale guidée
- **Portfolio parallèle** : Plusieurs stratégies en parallèle
- **Core-guided** : Exploitation des cores UNSAT

### Application à notre projet (1min)

```python
# Contraintes CP naturelles
model.AddNoOverlap3D(intervals_x, intervals_y, intervals_z)

# Optimisation intégrée
model.Minimize(max_vehicle_used)

# Solveur hybride
solver.Solve(model)  # Utilise CP automatiquement
```

---

## 🎓 Présentation Technique 4 : Recherche Locale

### Introduction (30s)

"La recherche locale est une méthode heuristique qui explore l'espace des solutions en se déplaçant de voisin en voisin pour améliorer une solution existante."

### Principe (1min)

**Algorithme Général** :

```
1. Partir d'une solution initiale S (ex: générée par FFD)
2. Tant que critère d'arrêt non atteint:
   a. Générer le voisinage V(S) (solutions proches)
   b. Choisir S' dans V(S) selon une stratégie
   c. S ← S'
```

**Voisinage** :
Définition de ce qui constitue une solution "proche".
Exemple : Déplacer un article d'un véhicule à un autre.

### Stratégies d'Exploration (1min30)

**1. Descente (Hill Climbing)**
Accepter uniquement les mouvements qui améliorent la solution.
_Risque_ : Blocage dans un optimum local.

**2. Recuit Simulé (Simulated Annealing)**
Accepter des mouvements dégradants avec une probabilité décroissante (Température).
Permet d'échapper aux optimums locaux.

**3. Recherche Tabou**
Interdire de revenir sur des solutions récemment visitées (liste tabou) pour forcer l'exploration.

### Application à notre projet (1min)

**Notre approche Ad-hoc** :

1. **Solution Initiale** : First Fit Decreasing
2. **Voisinage** :
   - `Move(item, vehicle)` : Déplacer un item vers un autre véhicule
   - `Swap(item1, item2)` : Échanger deux items
3. **Stratégie** : Descente avec redémarrages
   - On cherche à vider le véhicule le moins rempli
   - On déplace ses items vers d'autres véhicules

### Impact (30s)

- Très rapide même sur instances géantes (Gold)
- Pas de garantie d'optimalité mais souvent suffisant
- Complémentaire aux méthodes exactes (CP)

---

## 💡 Conseils pour la Soutenance

### Préparation

1. **Répéter** : Chronométrer chaque présentation (respecter les 4 min)
2. **Démonstration** : Préparer des exemples qui marchent à coup sûr
3. **Résultats** : Lancer les benchmarks avant pour avoir de vraies données
4. **Slides** : Maximum 5-6 slides pour la partie projet

### Pendant la Soutenance

1. **Clarté** : Parler lentement, expliquer avec des exemples
2. **Visuel** : Montrer la visualisation 3D (impressionnant)
3. **Honnêteté** : Si une méthode marche moins bien, l'expliquer
4. **Interaction** : Regarder les jurés, répondre aux questions

### Questions Probables

**Q1 : Pourquoi CP plutôt que SAT pur ?**
R : SAT nécessite discrétisation fine de l'espace 3D → explosion de variables. CP gère naturellement les domaines continus avec propagation sur bornes.

**Q2 : Comment gérer les très grandes instances (1000 items) ?**
R :

- Heuristiques de construction (FFD)
- LNS dans CP
- Parallélisation
- Décomposition du problème

**Q3 : La solution est-elle optimale ?**
R :

- CP : optimale si termine dans timeout, sinon meilleure trouvée
- MILP : optimale garantie avec preuve
- Comparaison avec borne inférieure (volume) pour valider

**Q4 : Amélioration future ?**
R :

- Rotation des articles (6 orientations)
- Heuristiques de pré-placement
- Contraintes de symétrie supplémentaires
- Hybridation CP + recherche locale

---

## 📋 Checklist Jour J

### À Préparer

- [ ] Laptop chargé + chargeur
- [ ] Code testé et fonctionnel
- [ ] Exemples de tests prêts
- [ ] Résultats de benchmark générés
- [ ] Slides préparées (PDF + PPTX en backup)
- [ ] Fichiers d'exemple sur le desktop
- [ ] Navigateur avec visualisation prête

### À Vérifier

- [ ] Python et dépendances installées
- [ ] Tests génèrent bien les fichiers
- [ ] Visualisation fonctionne
- [ ] Tous les membres ont répété leur partie
- [ ] Timing respecté (10 min projet + 4×4 min techniques)

### Plan B

- [ ] Code sur clé USB
- [ ] Slides en PDF (au cas où PPTX ne marche pas)
- [ ] Captures d'écran des résultats
- [ ] Version papier de la modélisation

---

## 🎯 Points Clés à Retenir

### Forces du Projet

✅ Modélisation rigoureuse et bien documentée
✅ Deux approches complémentaires (CP + Ad-hoc)
✅ Benchmarking exhaustif avec métriques variées
✅ Tests de scalabilité (5 à 1000 items)
✅ Code propre, modulaire et réplicable
✅ Visualisation 3D impressionnante

### À Mettre en Avant

- Comparaison argumentée des méthodes
- Prise en compte du contexte (leagues)
- Passage à l'échelle démontré
- Format de sortie respecté
- Réplicabilité totale

Bon courage pour la soutenance ! 🚀
