"""
Script principal pour résoudre le problème de bin packing 3D.
Supporte deux approches:
- Solveur générique: CP (OR-Tools)
- Approche ad-hoc: Heuristiques + Recherche locale (implémentation manuelle)
"""

import sys
import argparse
from typing import Tuple, List


def read_input(file_handle=sys.stdin) -> Tuple:
    """Lit l'entrée au format spécifié"""
    lines = file_handle.readlines()
    
    # Ligne 1 : dimensions du véhicule
    L, W, H = map(int, lines[0].strip().split())
    
    # Ligne 2 : nombre d'articles
    M = int(lines[1].strip())
    
    # Lignes suivantes : articles
    items = []
    for i in range(M):
        l, w, h, d = map(int, lines[2 + i].strip().split())
        items.append((l, w, h, d))
    
    return (L, W, H), M, items


def solve_with_cp(vehicle_dims, items, time_limit, max_vehicles):
    """Résout avec le solveur CP"""
    from src.solver_cp import Vehicle, Item, BinPacking3DSolver
    
    L, W, H = vehicle_dims
    vehicle = Vehicle(L, W, H)
    
    items_obj = [Item(l, w, h, d, i) for i, (l, w, h, d) in enumerate(items)]
    
    solver = BinPacking3DSolver(vehicle, items_obj, max_vehicles, time_limit)
    
    if solver.solve():
        return solver.get_solution()
    else:
        return None


def solve_with_adhoc(vehicle_dims, items, time_limit, max_vehicles):
    """Résout avec l'approche ad-hoc (heuristiques + recherche locale)"""
    # from src.solver_adhoc import solve_adhoc
    from src.ad_hoc.first_fit_decreasing.solver_ffd import solve_ffd
    from src.ad_hoc.binary_space_partitioning.solver_bsp import solve_bsp
    from src.common import Vehicle, Item
    
    L, W, H = vehicle_dims
    vehicle = Vehicle(L, W, H)
    
    items_obj = [Item(l, w, h, d, i) for i, (l, w, h, d) in enumerate(items)]
    
    status, placements, num_vehicles, solve_time = solve_bsp(
        vehicle, items_obj, time_limit, verbose=False
    )
    
    if status == "SAT":
        # Convertir au format solution
        solution = {
            'status': 'SAT',
            'num_vehicles': num_vehicles,
            'solve_time': solve_time,
            'items': []
        }
        for placed in placements:
            pos = placed.position
            item = placed.item
            # Utiliser les dimensions réelles (après rotation)
            x0, y0, z0, x1, y1, z1 = placed.get_bounds()
            solution['items'].append({
                'vehicle': pos.vehicle_id,
                'x0': x0,
                'y0': y0,
                'z0': z0,
                'x1': x1,
                'y1': y1,
                'z1': z1
            })
        return solution
    else:
        return None


def print_solution(solution):
    """Affiche la solution au format attendu"""
    if solution is None or solution['status'] != 'SAT':
        print("UNSAT")
    else:
        print("SAT")
        for item_sol in solution['items']:
            print(f"{item_sol['vehicle']} {item_sol['x0']} {item_sol['y0']} {item_sol['z0']} "
                  f"{item_sol['x1']} {item_sol['y1']} {item_sol['z1']}")


def main():
    parser = argparse.ArgumentParser(
        description='Solveur de bin packing 3D avec contraintes d\'ordre',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:
  # Utiliser CP (solveur générique) avec l'entrée standard
  python main.py --solver cp < input.txt
  
  # Utiliser l'approche ad-hoc avec un fichier d'entrée
  python main.py --solver adhoc --input tests/samples/input.sample
  
  # Utiliser CP avec limite de temps de 30 secondes
  python main.py --solver cp --time-limit 30 < input.txt
  
  # Visualiser le résultat
  python main.py --solver adhoc < input.txt > output.txt
  python src/visualize.py output.txt
        """
    )
    
    parser.add_argument('--solver', type=str, choices=['cp', 'adhoc'], default='cp',
                       help='Choix du solveur: cp (CP générique) ou adhoc (heuristiques + recherche locale)')
    parser.add_argument('--input', type=str,
                       help='Fichier d\'entrée (stdin par défaut)')
    parser.add_argument('--time-limit', type=int, default=300,
                       help='Limite de temps en secondes (défaut: 300)')
    parser.add_argument('--max-vehicles', type=int,
                       help='Nombre maximum de véhicules à considérer')
    parser.add_argument('--verbose', action='store_true',
                       help='Mode verbeux avec statistiques')
    
    args = parser.parse_args()
    
    # Lecture de l'entrée
    if args.input:
        with open(args.input, 'r') as f:
            vehicle_dims, num_items, items = read_input(f)
    else:
        vehicle_dims, num_items, items = read_input(sys.stdin)
    
    # Validation des contraintes
    from src.common import Vehicle, Item, validate_constraints
    v_obj = Vehicle(*vehicle_dims)
    i_objs = [Item(l, w, h, d, i) for i, (l, w, h, d) in enumerate(items)]
    validate_constraints(v_obj, i_objs)
    
    # Affichage des informations si mode verbeux
    if args.verbose:
        print(f"Véhicule: {vehicle_dims[0]}x{vehicle_dims[1]}x{vehicle_dims[2]}", file=sys.stderr)
        print(f"Nombre d'articles: {num_items}", file=sys.stderr)
        print(f"Solveur: {args.solver.upper()}", file=sys.stderr)
        print(f"Limite de temps: {args.time_limit}s", file=sys.stderr)
        print(f"Résolution en cours...", file=sys.stderr)
    
    # Résolution
    if args.solver == 'cp':
        solution = solve_with_cp(vehicle_dims, items, args.time_limit, args.max_vehicles)
    else:  # adhoc
        solution = solve_with_adhoc(vehicle_dims, items, args.time_limit, args.max_vehicles)
    
    # Affichage du résultat
    print_solution(solution)
    
    # Statistiques si mode verbeux
    if args.verbose and solution is not None and solution['status'] == 'SAT':
        print(f"\n✓ Solution trouvée!", file=sys.stderr)
        print(f"  Nombre de véhicules: {solution['num_vehicles']}", file=sys.stderr)
        print(f"  Temps de résolution: {solution['solve_time']:.2f}s", file=sys.stderr)
        if 'objective' in solution:
            print(f"  Valeur de l'objectif: {solution['objective']}", file=sys.stderr)
    elif args.verbose:
        print(f"\n✗ Aucune solution trouvée", file=sys.stderr)


if __name__ == "__main__":
    main()
