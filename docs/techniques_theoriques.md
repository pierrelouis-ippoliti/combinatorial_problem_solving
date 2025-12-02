# Techniques de Résolution - Documentation pour Soutenance

Ce document présente les bases théoriques et algorithmiques des différentes méthodes de résolution mentionnées dans le sujet.

---

## 1. Moteur de Propagation de Contraintes

### Principe

Le moteur de propagation de contraintes est le cœur des solveurs CP. Il réduit itérativement les domaines des variables en appliquant des règles de cohérence.

### Algorithme de Propagation (AC-3)

```
fonction PROPAGATION(contraintes, domaines):
    file ← toutes les contraintes

    tant que file non vide:
        c ← retirer(file)

        pour chaque variable v dans scope(c):
            domaine_avant ← domaine[v]
            domaine[v] ← {val ∈ domaine[v] | ∃ affectation cohérente avec c}

            si domaine[v] est vide:
                retourner ÉCHEC

            si domaine[v] ≠ domaine_avant:
                ajouter à file toutes les contraintes impliquant v

    retourner SUCCÈS
```

### Niveaux de Cohérence

- **Node consistency** : Contraintes unaires satisfaites
- **Arc consistency (AC)** : Pour chaque valeur d'une variable, il existe une valeur compatible dans chaque autre variable
- **Bounds consistency** : Propagation sur les bornes des domaines (plus efficace pour domaines continus)

### Dans notre projet

OR-Tools CP-SAT utilise un moteur de propagation sophistiqué avec:

- Propagation paresseuse (lazy propagation)
- Watchlists pour surveiller les contraintes actives
- Propagation incrémentale lors du backtracking

---

## 2. Propagateur de Contrainte Globale

### Concept

Une contrainte globale exprime une relation entre un nombre arbitraire de variables de manière compacte et efficace.

### Exemple : NoOverlap2D

Contrainte : Aucun rectangle ne se chevauche dans un espace 2D.

**Algorithme de Propagation pour NoOverlap2D:**

```
fonction PROPAGATE_NO_OVERLAP_2D(rectangles):
    pour chaque dimension d ∈ {x, y}:
        # Trier les rectangles par position minimale
        R_triés ← trier(rectangles, clé=lambda r: r.min[d])

        pour i de 0 à |R_triés| - 1:
            pour j de i + 1 à |R_triés|:
                si R_triés[i].max[d] > R_triés[j].min[d]:
                    # Possible chevauchement en dimension d

                    # Vérifier l'autre dimension
                    autre_d ← dimension opposée

                    si chevauchement_possible(R_triés[i], R_triés[j], autre_d):
                        # Propager : ils doivent être séparés
                        propager_separation(R_triés[i], R_triés[j])
```

### Propagation avancée : Sweep algorithm

```
fonction SWEEP_LINE_PROPAGATION(rectangles, dimension):
    événements ← []

    pour chaque rect ∈ rectangles:
        événements.append((rect.min[d], DÉBUT, rect))
        événements.append((rect.max[d], FIN, rect))

    trier(événements)
    actifs ← ensemble vide

    pour chaque (pos, type, rect) ∈ événements:
        si type == DÉBUT:
            pour chaque r_actif ∈ actifs:
                vérifier_et_propager_conflit(rect, r_actif)
            actifs.add(rect)
        sinon:  # FIN
            actifs.remove(rect)
```

### Dans notre projet

- **NoOverlap3D** : Extension en 3 dimensions
- Propagation efficace en O(n²) au lieu de O(n³) naïf
- Détection précoce d'impossibilités

---

## 3. DPLL (Davis-Putnam-Logemann-Loveland)

### Contexte

DPLL est l'algorithme fondamental pour résoudre SAT (satisfiabilité booléenne).

### Algorithme

```
fonction DPLL(formule, affectation):
    # Propagation unitaire
    tant que ∃ clause unitaire C dans formule:
        l ← unique littéral de C
        affectation ← affectation ∪ {l}
        formule ← simplifier(formule, l)

        si formule contient clause vide:
            retourner UNSAT

    # Pure literal elimination
    pour chaque variable v apparaissant sous une seule polarité:
        l ← littéral pur de v
        affectation ← affectation ∪ {l}
        formule ← simplifier(formule, l)

    # Test de satisfiabilité
    si formule est vide:
        retourner SAT avec affectation

    # Branchement
    l ← choisir_littéral(formule)

    si DPLL(formule ∧ l, affectation ∪ {l}) == SAT:
        retourner SAT

    retourner DPLL(formule ∧ ¬l, affectation ∪ {¬l})
```

### Heuristiques de branchement

- **VSIDS** (Variable State Independent Decaying Sum) : favoriser les variables apparaissant dans les conflits récents
- **BOHM** : choisir la variable maximisant le produit des occurrences positives et négatives

### Complexité

- **Pire cas** : O(2ⁿ) où n est le nombre de variables
- **En pratique** : Très efficace sur instances structurées grâce aux heuristiques

---

## 4. CDCL (Conflict-Driven Clause Learning)

### Extension de DPLL

CDCL améliore DPLL en apprenant des clauses lors des conflits.

### Algorithme

```
fonction CDCL(formule):
    affectation ← {}
    niveau_décision ← 0

    tant que vrai:
        # Propagation
        conflit ← BCP(formule, affectation)  # Boolean Constraint Propagation

        si conflit ≠ null:
            si niveau_décision == 0:
                retourner UNSAT

            # Analyse du conflit
            clause_apprise, niveau_backtrack ← analyser_conflit(conflit)
            formule ← formule ∪ {clause_apprise}

            # Backtrack non-chronologique
            backtrack(niveau_backtrack)
            niveau_décision ← niveau_backtrack

        sinon si toutes_variables_assignées(affectation):
            retourner SAT avec affectation

        sinon:
            # Décision
            niveau_décision ← niveau_décision + 1
            l ← choisir_littéral(formule, affectation)
            affectation ← affectation ∪ {l}
```

### Analyse de Conflit

```
fonction ANALYSER_CONFLIT(conflit, graphe_implication):
    # Construire le graphe d'implication
    # Trouver la coupe minimale (1-UIP : First Unique Implication Point)

    clause ← clause_de_conflit

    tant que nb_littéraux_niveau_courant(clause) > 1:
        # Résolution avec la cause du dernier littéral assigné
        lit ← dernier_littéral_assigné(clause)
        raison ← obtenir_raison(lit)
        clause ← résolution(clause, raison, lit)

    niveau_backtrack ← second_plus_haut_niveau(clause)

    retourner clause, niveau_backtrack
```

### Avantages

- **Apprentissage** : Évite de refaire les mêmes erreurs
- **Backtracking non-chronologique** : Saute directement au niveau pertinent
- **Redémarrages** : Échappe aux mauvaises branches

### Dans CP-SAT

OR-Tools CP-SAT intègre un solveur SAT basé sur CDCL pour les variables booléennes.

---

## 5. CP-SAT (Constraint Programming - SAT)

### Hybridation CP + SAT

CP-SAT combine les forces de la programmation par contraintes et de SAT.

### Architecture

```
Variables
    ↓
┌─────────────────────────┐
│  Couche CP              │  ← Contraintes globales, propagation
│  - Intervalles          │
│  - AllDifferent         │
│  - NoOverlap            │
└────────┬────────────────┘
         ↓
┌─────────────────────────┐
│  Couche SAT (CDCL)      │  ← Recherche, apprentissage
│  - Clauses booléennes   │
│  - Conflit learning     │
└─────────────────────────┘
```

### Fonctionnalités Clés

**1. Linéarisation**
Les contraintes CP sont converties en contraintes linéaires et clauses SAT:

```
AllDifferent(x₁, x₂, x₃)  →
    x₁ ≠ x₂ ∧ x₁ ≠ x₃ ∧ x₂ ≠ x₃  →
    Clauses SAT encodant les inégalités
```

**2. Lazy Clause Generation**
Génération de clauses à la demande lors de la résolution.

**3. Objective-driven Search**

```
fonction OPTIMIZE(problème, objectif):
    meilleure_valeur ← +∞

    tant que vrai:
        ajouter_contrainte(objectif < meilleure_valeur)
        solution ← résoudre(problème)

        si solution == UNSAT:
            retourner meilleure_solution

        meilleure_valeur ← valeur(solution, objectif)
        meilleure_solution ← solution
```

### Techniques d'OR-Tools CP-SAT

- **LNS (Large Neighborhood Search)** : Recherche locale guidée
- **Core-guided** : Utilisation de cores UNSAT pour optimisation
- **Restart policies** : Luby, geometric
- **Parallelisation** : Portfolio de stratégies

---

## 6. Le Simplexe

### Contexte

Algorithme pour résoudre des problèmes de programmation linéaire (PL).

### Forme Standard

```
minimiser    c'x
sous         Ax = b
             x ≥ 0
```

### Algorithme

```
fonction SIMPLEXE(A, b, c):
    # Initialisation : trouver une base réalisable
    base ← base_initiale(A, b)
    x ← solution_de_base(base)

    tant que vrai:
        # Calculer les coûts réduits
        y ← résoudre(A_base' * y = c_base)
        c_réduits ← c_hors_base - A_hors_base' * y

        # Test d'optimalité
        si c_réduits ≥ 0:
            retourner x  # Solution optimale

        # Choisir variable entrante
        j ← indice tel que c_réduits[j] < 0  # règle de Bland pour éviter cyclage

        # Calculer direction
        d ← résoudre(A_base * d = A_j)

        # Test de non-bornitude
        si d ≤ 0:
            retourner "non borné"

        # Choisir variable sortante (ratio test)
        i ← argmin{x_base[k] / d[k] | d[k] > 0}

        # Pivoter
        remplacer base[i] par j
        mettre_à_jour x
```

### Complexité

- **Moyenne** : Polynomial en pratique
- **Pire cas** : Exponentiel (rare)

### Méthode Révisée du Simplexe

Plus efficace en exploitant la décomposition LU de la base.

---

## 7. Branch and Cut

### Extension de Branch and Bound

Branch and Cut combine énumération et génération de coupes.

### Algorithme

```
fonction BRANCH_AND_CUT(problème):
    file ← {problème}
    meilleure_solution ← null
    meilleure_valeur ← +∞

    tant que file non vide:
        nœud ← extraire(file)

        # Relaxation linéaire
        (x_relax, val_relax) ← résoudre_PL(relaxation(nœud))

        si val_relax ≥ meilleure_valeur:
            continue  # Élaguer par borne

        # Génération de coupes
        coupes ← générer_coupes(x_relax, nœud)
        si coupes non vide:
            nœud ← ajouter_contraintes(nœud, coupes)
            file.ajouter(nœud)
            continue

        # Solution entière ?
        si x_relax est entier:
            si val_relax < meilleure_valeur:
                meilleure_solution ← x_relax
                meilleure_valeur ← val_relax
            continue

        # Branchement
        var ← choisir_variable_fractionnaire(x_relax)
        nœud_gauche ← ajouter_contrainte(nœud, var ≤ ⌊x_relax[var]⌋)
        nœud_droit ← ajouter_contrainte(nœud, var ≥ ⌈x_relax[var]⌉)

        file.ajouter(nœud_gauche)
        file.ajouter(nœud_droit)

    retourner meilleure_solution
```

### Types de Coupes

**1. Coupes de Gomory**

```
Pour une contrainte Σ aⱼxⱼ = b avec solution fractionnaire x*:
Coupe : Σ (aⱼ - ⌊aⱼ⌋)xⱼ ≥ b - ⌊b⌋
```

**2. Coupes de Clique**
Pour problèmes de graphes, exploitent la structure de cliques.

**3. Coupes de Couverture**
Pour contraintes de type "knapsack".

### Stratégies

- **Séparation** : Comment générer les coupes
- **Branchement** : Strong branching, pseudocost branching
- **Élagage** : Bound-based, dominance-based

---

## 8. Recherche Locale

### Principe

Exploration de l'espace de solutions en se déplaçant de voisin en voisin.

### Schéma Général

```
fonction RECHERCHE_LOCALE(solution_initiale, voisinage):
    s ← solution_initiale
    meilleure_s ← s

    tant que critère_arrêt non atteint:
        s' ← choisir_voisin(voisinage(s))

        si accepter(s, s'):
            s ← s'

            si qualité(s) > qualité(meilleure_s):
                meilleure_s ← s

    retourner meilleure_s
```

### Simulated Annealing

```
fonction SIMULATED_ANNEALING(s₀, T₀, α):
    s ← s₀
    T ← T₀

    tant que T > T_min:
        s' ← voisin_aléatoire(s)
        Δ ← coût(s') - coût(s)

        si Δ < 0:
            s ← s'  # Amélioration : accepter
        sinon:
            si random() < exp(-Δ / T):
                s ← s'  # Dégradation : accepter avec probabilité

        T ← α * T  # Refroidissement

    retourner s
```

**Paramètres** :

- **T₀** : Température initiale (élevée)
- **α** : Taux de refroidissement (0.95-0.99)
- **T_min** : Température minimale

### Recherche Tabou

```
fonction RECHERCHE_TABOU(s₀, taille_tabou):
    s ← s₀
    meilleure_s ← s
    liste_tabou ← []

    pour iter de 1 à max_iter:
        voisins ← voisinage(s) \ liste_tabou

        s' ← argmin{coût(v) | v ∈ voisins}

        si coût(s') < coût(meilleure_s):  # Aspiration
            s ← s'
            meilleure_s ← s
        sinon si s' non tabou:
            s ← s'

        liste_tabou.ajouter(mouvement(s → s'))
        si |liste_tabou| > taille_tabou:
            liste_tabou.retirer_plus_ancien()

    retourner meilleure_s
```

### Avantages et Inconvénients

**Avantages** :

- Rapide sur grandes instances
- Trouve de bonnes solutions (pas forcément optimales)
- Flexible et adaptable

**Inconvénients** :

- Pas de garantie d'optimalité
- Sensible aux paramètres
- Peut rester bloqué dans optimum local

---

## Comparaison des Méthodes

| Méthode              | Type        | Garantie          | Rapidité    | Scalabilité   |
| -------------------- | ----------- | ----------------- | ----------- | ------------- |
| **CP**               | Exact       | Optimalité\*      | Moyenne     | Bonne (≤ 500) |
| **DPLL/CDCL**        | Exact       | Satisfaction      | Rapide      | Excellente    |
| **CP-SAT**           | Exact       | Optimalité        | Rapide      | Bonne         |
| **Simplexe**         | Exact       | Optimalité (PL)   | Très rapide | Excellente    |
| **Branch & Cut**     | Exact       | Optimalité (MILP) | Moyenne     | Moyenne       |
| **Recherche Locale** | Heuristique | Aucune            | Très rapide | Excellente    |

\*avec timeout suffisant

---

## Application à Notre Problème

### Bin Packing 3D

**Pourquoi CP-SAT ?**

1. **Contraintes géométriques** → Propagateurs efficaces
2. **Objectif de minimisation** → Optimisation intégrée
3. **Contraintes disjonctives** → Gestion native
4. **Scalabilité acceptable** → Bronze à Gold

**Pourquoi MILP ?**

1. **Validation** → Garantie d'optimalité
2. **Bornes** → Qualité de solution
3. **Maturité solveurs** → Robustesse

**Pourquoi pas Recherche Locale ?**

1. Difficile de maintenir faisabilité géométrique
2. Pas de garantie sur qualité
3. Moins adapté aux contraintes complexes

---

## Références

- Handbook of Constraint Programming (Rossi, van Beek, Walsh)
- Handbook of Satisfiability (Biere et al.)
- Integer Programming (Wolsey)
- Handbook of Metaheuristics (Gendreau, Potvin)
- Google OR-Tools Documentation
