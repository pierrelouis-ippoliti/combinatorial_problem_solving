"""
Solveur basé sur la Programmation par Contraintes (CP) avec OR-Tools
pour le problème de bin packing 3D avec contraintes d'ordre de livraison.

Approche:
- Utilisation de CP d'OR-Tools (Google)
- Variables d'intervalles pour chaque dimension
- Contrainte NoOverlap2D pour gérer le non-chevauchement
- Contraintes de précédence pour les ordres de livraison
- Minimisation du nombre de véhicules utilisés
"""

from ortools.sat.python import cp_model
import sys
from typing import List, Tuple, Optional
import time

from .common import Item, Vehicle


class BinPacking3DSolver:
    """Solveur CP pour le bin packing 3D"""
    
    def __init__(self, vehicle: Vehicle, items: List[Item], max_vehicles: int = None, time_limit: int = 300):
        self.vehicle = vehicle
        self.items = items
        self.n_items = len(items)
        
        # Estimation du nombre max de véhicules nécessaires
        if max_vehicles is None:
            total_volume = sum(item.volume for item in items)
            self.max_vehicles = min(self.n_items, (total_volume + vehicle.volume - 1) // vehicle.volume + 1)
        else:
            self.max_vehicles = max_vehicles
            
        self.time_limit = time_limit
        self.model = cp_model.CpModel()
        self.solution = None
        
    def check_feasibility(self) -> bool:
        """Vérifie si le problème est faisable (aucun article trop grand)"""
        for item in self.items:
            if not self.vehicle.can_fit(item):
                return False
        return True
    
    def build_model(self):
        """Construit le modèle CP"""
        
        # Variables de décision pour chaque article
        self.x = []  # Position x (longueur)
        self.y = []  # Position y (largeur)
        self.z = []  # Position z (hauteur)
        self.vehicle_id = []  # ID du véhicule
        
        # Variables de fin de placement
        self.x_end = []
        self.y_end = []
        self.z_end = []
        
        # Intervalles pour chaque dimension
        self.x_intervals = []
        self.y_intervals = []
        self.z_intervals = []
        
        # Création des variables pour chaque article
        for i, item in enumerate(self.items):
            # Variables de dimensions (avec rotation)
            # On utilise les orientations possibles
            orientations = item.get_orientations()
            orientation_bools = [self.model.NewBoolVar(f'orient_{i}_{k}') for k in range(len(orientations))]
            self.model.Add(sum(orientation_bools) == 1)
            
            dx_var = self.model.NewIntVar(1, self.vehicle.length, f'dx_{i}')
            dy_var = self.model.NewIntVar(1, self.vehicle.width, f'dy_{i}')
            dz_var = self.model.NewIntVar(1, self.vehicle.height, f'dz_{i}')
            
            self.model.Add(dx_var == sum(orientations[k][0] * orientation_bools[k] for k in range(len(orientations))))
            self.model.Add(dy_var == sum(orientations[k][1] * orientation_bools[k] for k in range(len(orientations))))
            self.model.Add(dz_var == sum(orientations[k][2] * orientation_bools[k] for k in range(len(orientations))))

            # Variables de position
            # Note: la borne sup dépend de la dimension choisie, on met le max possible
            x_var = self.model.NewIntVar(0, self.vehicle.length, f'x_{i}')
            y_var = self.model.NewIntVar(0, self.vehicle.width, f'y_{i}')
            z_var = self.model.NewIntVar(0, self.vehicle.height, f'z_{i}')
            
            # Variables de fin
            x_end_var = self.model.NewIntVar(0, self.vehicle.length, f'x_end_{i}')
            y_end_var = self.model.NewIntVar(0, self.vehicle.width, f'y_end_{i}')
            z_end_var = self.model.NewIntVar(0, self.vehicle.height, f'z_end_{i}')
            
            # Contraintes de cohérence
            self.model.Add(x_end_var == x_var + dx_var)
            self.model.Add(y_end_var == y_var + dy_var)
            self.model.Add(z_end_var == z_var + dz_var)
            
            # ID du véhicule
            vehicle_var = self.model.NewIntVar(0, self.max_vehicles - 1, f'vehicle_{i}')
            
            # Intervalles pour les contraintes de non-chevauchement
            x_interval = self.model.NewIntervalVar(x_var, dx_var, x_end_var, f'x_interval_{i}')
            y_interval = self.model.NewIntervalVar(y_var, dy_var, y_end_var, f'y_interval_{i}')
            z_interval = self.model.NewIntervalVar(z_var, dz_var, z_end_var, f'z_interval_{i}')
            
            self.x.append(x_var)
            self.y.append(y_var)
            self.z.append(z_var)
            self.x_end.append(x_end_var)
            self.y_end.append(y_end_var)
            self.z_end.append(z_end_var)
            self.vehicle_id.append(vehicle_var)
            self.x_intervals.append(x_interval)
            self.y_intervals.append(y_interval)
            self.z_intervals.append(z_interval)
        
        # Contraintes de non-chevauchement pour les articles dans le même véhicule
        # Nous devons créer des contraintes conditionnelles
        for i in range(self.n_items):
            for j in range(i + 1, self.n_items):
                # Variable booléenne : les deux articles sont dans le même véhicule
                same_vehicle = self.model.NewBoolVar(f'same_vehicle_{i}_{j}')
                self.model.Add(self.vehicle_id[i] == self.vehicle_id[j]).OnlyEnforceIf(same_vehicle)
                self.model.Add(self.vehicle_id[i] != self.vehicle_id[j]).OnlyEnforceIf(same_vehicle.Not())
                
                # Si dans le même véhicule, pas de chevauchement dans au moins une dimension
                # Contrainte de non-chevauchement en 3D
                # Au moins une des conditions suivantes doit être vraie:
                # x_end[i] <= x[j] OU x_end[j] <= x[i] (séparation en X)
                # y_end[i] <= y[j] OU y_end[j] <= y[i] (séparation en Y)
                # z_end[i] <= z[j] OU z_end[j] <= z[i] (séparation en Z)
                
                b_x_left = self.model.NewBoolVar(f'b_x_left_{i}_{j}')
                b_x_right = self.model.NewBoolVar(f'b_x_right_{i}_{j}')
                b_y_left = self.model.NewBoolVar(f'b_y_left_{i}_{j}')
                b_y_right = self.model.NewBoolVar(f'b_y_right_{i}_{j}')
                b_z_down = self.model.NewBoolVar(f'b_z_down_{i}_{j}')
                b_z_up = self.model.NewBoolVar(f'b_z_up_{i}_{j}')
                
                self.model.Add(self.x_end[i] <= self.x[j]).OnlyEnforceIf(b_x_left)
                self.model.Add(self.x_end[i] > self.x[j]).OnlyEnforceIf(b_x_left.Not())
                
                self.model.Add(self.x_end[j] <= self.x[i]).OnlyEnforceIf(b_x_right)
                self.model.Add(self.x_end[j] > self.x[i]).OnlyEnforceIf(b_x_right.Not())
                
                self.model.Add(self.y_end[i] <= self.y[j]).OnlyEnforceIf(b_y_left)
                self.model.Add(self.y_end[i] > self.y[j]).OnlyEnforceIf(b_y_left.Not())
                
                self.model.Add(self.y_end[j] <= self.y[i]).OnlyEnforceIf(b_y_right)
                self.model.Add(self.y_end[j] > self.y[i]).OnlyEnforceIf(b_y_right.Not())
                
                self.model.Add(self.z_end[i] <= self.z[j]).OnlyEnforceIf(b_z_down)
                self.model.Add(self.z_end[i] > self.z[j]).OnlyEnforceIf(b_z_down.Not())
                
                self.model.Add(self.z_end[j] <= self.z[i]).OnlyEnforceIf(b_z_up)
                self.model.Add(self.z_end[j] > self.z[i]).OnlyEnforceIf(b_z_up.Not())
                
                # Si même véhicule, au moins une séparation doit être vraie
                self.model.AddBoolOr([b_x_left, b_x_right, b_y_left, b_y_right, b_z_down, b_z_up]).OnlyEnforceIf(same_vehicle)
        
        # Contraintes d'ordre de livraison (Gold League)
        for i in range(self.n_items):
            for j in range(self.n_items):
                if i != j:
                    item_i = self.items[i]
                    item_j = self.items[j]
                    
                    # Si les deux ont des ordres de livraison et i doit être livré avant j
                    if (item_i.delivery_order != -1 and 
                        item_j.delivery_order != -1 and 
                        item_i.delivery_order < item_j.delivery_order):
                        
                        # Variable : même véhicule
                        same_vehicle = self.model.NewBoolVar(f'delivery_same_{i}_{j}')
                        self.model.Add(self.vehicle_id[i] == self.vehicle_id[j]).OnlyEnforceIf(same_vehicle)
                        self.model.Add(self.vehicle_id[i] != self.vehicle_id[j]).OnlyEnforceIf(same_vehicle.Not())
                        
                        # Si même véhicule, i doit être à l'arrière (x plus grand) ou au-dessus (z plus grand)
                        b_behind = self.model.NewBoolVar(f'behind_{i}_{j}')
                        b_above = self.model.NewBoolVar(f'above_{i}_{j}')
                        
                        self.model.Add(self.x[i] > self.x[j]).OnlyEnforceIf(b_behind)
                        self.model.Add(self.x[i] <= self.x[j]).OnlyEnforceIf(b_behind.Not())
                        
                        self.model.Add(self.z[i] > self.z[j]).OnlyEnforceIf(b_above)
                        self.model.Add(self.z[i] <= self.z[j]).OnlyEnforceIf(b_above.Not())
                        
                        self.model.AddBoolOr([b_behind, b_above]).OnlyEnforceIf(same_vehicle)
        
        # Bris de symétrie : le premier article va dans le véhicule 0
        if self.n_items > 0:
            self.model.Add(self.vehicle_id[0] == 0)
        
        # Bris de symétrie : chaque article i peut aller au max dans le véhicule max(vehicle[0..i-1]) + 1
        for i in range(1, self.n_items):
            max_prev_vehicle = self.model.NewIntVar(0, self.max_vehicles - 1, f'max_prev_{i}')
            self.model.AddMaxEquality(max_prev_vehicle, self.vehicle_id[:i])
            self.model.Add(self.vehicle_id[i] <= max_prev_vehicle + 1)
        
        # Objectif : minimiser le nombre de véhicules utilisés
        max_vehicle_used = self.model.NewIntVar(0, self.max_vehicles - 1, 'max_vehicle_used')
        self.model.AddMaxEquality(max_vehicle_used, self.vehicle_id)
        
        # On minimise max_vehicle_used (le nombre de véhicules sera max_vehicle_used + 1)
        self.model.Minimize(max_vehicle_used)
    
    def solve(self) -> bool:
        """Résout le modèle"""
        if not self.check_feasibility():
            return False
        
        self.build_model()
        
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = self.time_limit
        solver.parameters.log_search_progress = False
        
        status = solver.Solve(self.model)
        
        if status in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            # Calculer le nombre de véhicules utilisés
            if self.vehicle_id:
                max_vehicle = max(solver.Value(self.vehicle_id[i]) for i in range(self.n_items))
                num_vehicles = max_vehicle + 1
            else:
                num_vehicles = 0
            
            self.solution = {
                'status': 'SAT',
                'items': [],
                'num_vehicles': num_vehicles,
                'solve_time': solver.WallTime(),
                'objective': solver.ObjectiveValue()
            }
            
            for i in range(self.n_items):
                self.solution['items'].append({
                    'vehicle': solver.Value(self.vehicle_id[i]),
                    'x0': solver.Value(self.x[i]),
                    'y0': solver.Value(self.y[i]),
                    'z0': solver.Value(self.z[i]),
                    'x1': solver.Value(self.x_end[i]),
                    'y1': solver.Value(self.y_end[i]),
                    'z1': solver.Value(self.z_end[i])
                })
            
            return True
        else:
            return False
    
    def get_solution(self) -> Optional[dict]:
        """Retourne la solution trouvée"""
        return self.solution
    
    def print_solution(self):
        """Affiche la solution au format attendu"""
        if self.solution is None or self.solution['status'] != 'SAT':
            print("UNSAT")
        else:
            print("SAT")
            for item_sol in self.solution['items']:
                print(f"{item_sol['vehicle']} {item_sol['x0']} {item_sol['y0']} {item_sol['z0']} "
                      f"{item_sol['x1']} {item_sol['y1']} {item_sol['z1']}")


def read_input(file_handle=sys.stdin) -> Tuple[Vehicle, List[Item]]:
    """Lit l'entrée au format spécifié"""
    lines = file_handle.readlines()
    
    # Ligne 1 : dimensions du véhicule
    L, W, H = map(int, lines[0].strip().split())
    vehicle = Vehicle(L, W, H)
    
    # Ligne 2 : nombre d'articles
    M = int(lines[1].strip())
    
    # Lignes suivantes : articles
    items = []
    for i in range(M):
        l, w, h, d = map(int, lines[2 + i].strip().split())
        items.append(Item(l, w, h, d, i))
    
    return vehicle, items


def main():
    """Point d'entrée principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Solveur CP pour bin packing 3D')
    parser.add_argument('--input', type=str, help='Fichier d\'entrée (stdin par défaut)')
    parser.add_argument('--time-limit', type=int, default=300, help='Limite de temps en secondes')
    parser.add_argument('--max-vehicles', type=int, help='Nombre maximum de véhicules')
    
    args = parser.parse_args()
    
    # Lecture de l'entrée
    if args.input:
        with open(args.input, 'r') as f:
            vehicle, items = read_input(f)
    else:
        vehicle, items = read_input(sys.stdin)
    
    # Résolution
    solver = BinPacking3DSolver(vehicle, items, args.max_vehicles, args.time_limit)
    
    if solver.solve():
        solver.print_solution()
    else:
        print("UNSAT")


if __name__ == "__main__":
    main()
