"""
Script de validation pour vérifier qu'une solution respecte toutes les contraintes.
Utile pour déboguer et vérifier la validité des solutions.
"""

import sys
import argparse


def read_input(filename):
    """Lit le fichier d'entrée"""
    with open(filename, 'r') as f:
        lines = f.readlines()
    
    # Dimensions du véhicule
    L, W, H = map(int, lines[0].strip().split())
    
    # Nombre d'articles
    M = int(lines[1].strip())
    
    # Articles
    items = []
    for i in range(M):
        l, w, h, d = map(int, lines[2 + i].strip().split())
        items.append({'index': i, 'l': l, 'w': w, 'h': h, 'd': d})
    
    return (L, W, H), items


def read_solution(filename):
    """Lit le fichier de solution"""
    with open(filename, 'r') as f:
        lines = f.readlines()
    
    status = lines[0].strip()
    if status != 'SAT':
        return status, []
    
    placements = []
    for line in lines[1:]:
        if line.strip():
            parts = list(map(int, line.strip().split()))
            if len(parts) == 7:
                v, x0, y0, z0, x1, y1, z1 = parts
                placements.append({
                    'vehicle': v,
                    'x0': x0, 'y0': y0, 'z0': z0,
                    'x1': x1, 'y1': y1, 'z1': z1
                })
    
    return status, placements


def validate_solution(vehicle_dims, items, placements):
    """Valide une solution"""
    L, W, H = vehicle_dims
    errors = []
    warnings = []
    
    # Vérifier le nombre de placements
    if len(placements) != len(items):
        errors.append(f"Nombre de placements incorrect: {len(placements)} au lieu de {len(items)}")
        return errors, warnings
    
    # Valider chaque placement
    for i, (item, placement) in enumerate(zip(items, placements)):
        # Vérifier les dimensions
        length = placement['x1'] - placement['x0']
        width = placement['y1'] - placement['y0']
        height = placement['z1'] - placement['z0']
        
        if length != item['l'] or width != item['w'] or height != item['h']:
            errors.append(f"Article {i}: dimensions incorrectes "
                         f"({length}×{width}×{height} au lieu de {item['l']}×{item['w']}×{item['h']})")
        
        # Vérifier les limites du véhicule
        if placement['x0'] < 0 or placement['x1'] > L:
            errors.append(f"Article {i}: dépasse les limites en X ({placement['x0']}-{placement['x1']}, max {L})")
        
        if placement['y0'] < 0 or placement['y1'] > W:
            errors.append(f"Article {i}: dépasse les limites en Y ({placement['y0']}-{placement['y1']}, max {W})")
        
        if placement['z0'] < 0 or placement['z1'] > H:
            errors.append(f"Article {i}: dépasse les limites en Z ({placement['z0']}-{placement['z1']}, max {H})")
    
    # Vérifier le non-chevauchement
    for i in range(len(placements)):
        for j in range(i + 1, len(placements)):
            pi = placements[i]
            pj = placements[j]
            
            # Seulement si dans le même véhicule
            if pi['vehicle'] == pj['vehicle']:
                # Chevauchement si aucune séparation
                overlap_x = not (pi['x1'] <= pj['x0'] or pj['x1'] <= pi['x0'])
                overlap_y = not (pi['y1'] <= pj['y0'] or pj['y1'] <= pi['y0'])
                overlap_z = not (pi['z1'] <= pj['z0'] or pj['z1'] <= pi['z0'])
                
                if overlap_x and overlap_y and overlap_z:
                    errors.append(f"Chevauchement entre articles {i} et {j} dans véhicule {pi['vehicle']}")
    
    # Vérifier les contraintes d'ordre de livraison
    for i in range(len(items)):
        for j in range(len(items)):
            if i != j:
                item_i = items[i]
                item_j = items[j]
                pi = placements[i]
                pj = placements[j]
                
                # Si même véhicule et ordre de livraison défini
                if (pi['vehicle'] == pj['vehicle'] and 
                    item_i['d'] != -1 and item_j['d'] != -1 and 
                    item_i['d'] < item_j['d']):
                    
                    # i doit être livré avant j, donc i doit être à l'arrière (x plus grand) ou au-dessus (z plus grand)
                    if not (pi['x0'] > pj['x0'] or pi['z0'] > pj['z0']):
                        errors.append(f"Contrainte d'ordre violée: article {i} (ordre {item_i['d']}) "
                                    f"doit être livré avant {j} (ordre {item_j['d']}) "
                                    f"mais n'est pas correctement positionné")
    
    # Statistiques
    num_vehicles = len(set(p['vehicle'] for p in placements))
    total_volume = sum(item['l'] * item['w'] * item['h'] for item in items)
    vehicle_volume = L * W * H
    utilization = (total_volume / (num_vehicles * vehicle_volume)) * 100
    
    warnings.append(f"Nombre de véhicules utilisés: {num_vehicles}")
    warnings.append(f"Taux d'utilisation moyen: {utilization:.1f}%")
    
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description='Valide une solution de bin packing 3D')
    parser.add_argument('input', help='Fichier d\'entrée')
    parser.add_argument('solution', help='Fichier de solution')
    
    args = parser.parse_args()
    
    # Lire l'entrée et la solution
    vehicle_dims, items = read_input(args.input)
    status, placements = read_solution(args.solution)
    
    print(f"Validation de la solution pour {args.input}")
    print(f"Véhicule: {vehicle_dims[0]}×{vehicle_dims[1]}×{vehicle_dims[2]}")
    print(f"Nombre d'articles: {len(items)}")
    print(f"Statut: {status}\n")
    
    if status != 'SAT':
        print("La solution indique UNSAT, rien à valider.")
        return
    
    # Valider
    errors, warnings = validate_solution(vehicle_dims, items, placements)
    
    # Afficher les résultats
    if errors:
        print("❌ ERREURS DÉTECTÉES:")
        for error in errors:
            print(f"  - {error}")
        print()
    
    if warnings:
        print("ℹ️  INFORMATIONS:")
        for warning in warnings:
            print(f"  - {warning}")
        print()
    
    if not errors:
        print("✅ La solution est VALIDE!")
        return 0
    else:
        print("❌ La solution est INVALIDE!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
