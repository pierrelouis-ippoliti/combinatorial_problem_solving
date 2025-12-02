"""
Solveur ad-hoc pour le problème de bin packing 3D avec contraintes d'ordre de livraison.

Approche: Heuristiques constructives + Recherche locale
- Pas de bibliothèque externe de résolution
- Implémentation manuelle de la modélisation et résolution
- Heuristiques: First Fit Decreasing (FFD), Best Fit
- Recherche locale: Descente avec voisinages (swap, move, 2-opt)
- Gestion des contraintes d'ordre de livraison
"""

import sys
from typing import List, Tuple, Optional, Set
import time
import copy
from dataclasses import dataclass

from .common import Item, Vehicle


@dataclass
class Position:
    """Position 3D d'un article dans un véhicule"""
    x: int
    y: int
    z: int
    vehicle_id: int


class PlacedItem:
    """Article placé avec sa position et ses dimensions (après rotation)"""
    def __init__(self, item: Item, position: Position, dimensions: Tuple[int, int, int] = None):
        self.item = item
        self.position = position
        # Si dimensions non spécifiées, utiliser celles de l'item (pas de rotation)
        if dimensions is None:
            self.dimensions = (item.length, item.width, item.height)
        else:
            self.dimensions = dimensions
    
    def get_bounds(self) -> Tuple[int, int, int, int, int, int]:
        """Retourne les coordonnées (x1, y1, z1, x2, y2, z2)"""
        pos = self.position
        l, w, h = self.dimensions
        return (
            pos.x, pos.y, pos.z,
            pos.x + l,
            pos.y + w,
            pos.z + h
        )
    
    def overlaps(self, other: 'PlacedItem') -> bool:
        """Vérifie si deux articles se chevauchent"""
        if self.position.vehicle_id != other.position.vehicle_id:
            return False
        
        x1, y1, z1, x2, y2, z2 = self.get_bounds()
        ox1, oy1, oz1, ox2, oy2, oz2 = other.get_bounds()
        
        # Pas de chevauchement si séparés sur au moins un axe
        if x2 <= ox1 or ox2 <= x1:
            return False
        if y2 <= oy1 or oy2 <= y1:
            return False
        if z2 <= oz1 or oz2 <= z1:
            return False
        
        return True


class BinPacking3DAdHoc:
    """Solveur ad-hoc pour le bin packing 3D"""
    
    def __init__(self, vehicle: Vehicle, items: List[Item], time_limit: int = 300):
        self.vehicle = vehicle
        self.items = items
        self.n_items = len(items)
        self.time_limit = time_limit
        
        # Estimation du nombre max de véhicules
        total_volume = sum(item.volume for item in items)
        self.max_vehicles = min(self.n_items, (total_volume + vehicle.volume - 1) // vehicle.volume + 1)
        
        self.best_solution: Optional[List[PlacedItem]] = None
        self.best_num_vehicles = float('inf')
    
    def solve(self, verbose: bool = False) -> Tuple[str, List[PlacedItem], int, float]:
        """
        Résout le problème avec approche ad-hoc
        Retourne: (status, placements, nb_vehicules, temps)
        """
        start_time = time.time()
        
        if verbose:
            print("Résolution ad-hoc en cours...", file=sys.stderr)
            print(f"  Articles: {self.n_items}", file=sys.stderr)
            print(f"  Volume véhicule: {self.vehicle.volume}", file=sys.stderr)
        
        # Phase 1: Construction avec heuristique FFD (First Fit Decreasing)
        initial_solution = self._construct_ffd()
        
        if initial_solution is None:
            return ("UNSAT", [], 0, time.time() - start_time)
        
        self.best_solution = initial_solution
        self.best_num_vehicles = self._count_vehicles(initial_solution)
        
        if verbose:
            print(f"  Solution initiale (FFD): {self.best_num_vehicles} véhicules", file=sys.stderr)
        
        # Phase 2: Recherche locale (si temps disponible)
        elapsed = time.time() - start_time
        if elapsed < self.time_limit * 0.8:
            improved = self._local_search(start_time, verbose)
            if verbose and improved:
                print(f"  Après recherche locale: {self.best_num_vehicles} véhicules", file=sys.stderr)
        
        solve_time = time.time() - start_time
        
        if self.best_solution:
            return ("SAT", self.best_solution, self.best_num_vehicles, solve_time)
        else:
            return ("UNSAT", [], 0, solve_time)
    
    def _construct_ffd(self) -> Optional[List[PlacedItem]]:
        """Construction avec First Fit Decreasing"""
        # Trier les articles par volume décroissant (plus gros d'abord)
        sorted_items = sorted(self.items, key=lambda x: x.volume, reverse=True)
        
        placements: List[PlacedItem] = []
        vehicles_used: List[List[PlacedItem]] = []
        
        for item in sorted_items:
            placed = False
            
            # Essayer de placer dans un véhicule existant
            for vehicle_id, vehicle_items in enumerate(vehicles_used):
                result = self._find_position_in_vehicle(item, vehicle_items, vehicle_id)
                if result:
                    position, dims = result
                    placed_item = PlacedItem(item, position, dims)
                    placements.append(placed_item)
                    vehicle_items.append(placed_item)
                    placed = True
                    break
            
            # Si pas placé, créer un nouveau véhicule
            if not placed:
                if len(vehicles_used) >= self.max_vehicles:
                    return None  # Trop de véhicules nécessaires
                
                vehicle_id = len(vehicles_used)
                position = Position(0, 0, 0, vehicle_id)
                
                # Vérifier que l'article rentre dans le véhicule (avec rotation)
                if not self.vehicle.can_fit(item):
                    return None
                
                # Trouver une orientation valide pour le véhicule vide
                valid_dims = None
                for dims in item.get_orientations():
                    l, w, h = dims
                    if l <= self.vehicle.length and w <= self.vehicle.width and h <= self.vehicle.height:
                        valid_dims = dims
                        break
                
                if valid_dims is None:
                    return None
                
                placed_item = PlacedItem(item, position, valid_dims)
                placements.append(placed_item)
                vehicles_used.append([placed_item])
        
        # Vérifier les contraintes d'ordre de livraison
        if not self._check_delivery_constraints(placements):
            # Essayer de réarranger pour respecter les contraintes
            placements = self._fix_delivery_constraints(placements)
            if placements is None:
                return None
        
        return placements
    
    def _find_position_in_vehicle(self, item: Item, vehicle_items: List[PlacedItem], 
                                   vehicle_id: int) -> Optional[Tuple[Position, Tuple[int, int, int]]]:
        """Trouve une position valide et une orientation pour un article dans un véhicule"""
        # Stratégie: essayer les coins et positions le long des articles existants
        candidate_positions = [(0, 0, 0)]
        
        # Ajouter des positions basées sur les articles existants
        for placed in vehicle_items:
            x1, y1, z1, x2, y2, z2 = placed.get_bounds()
            # Positions à droite, devant, au-dessus
            candidate_positions.extend([
                (x2, y1, z1), (x1, y2, z1), (x1, y1, z2),
                (x2, y2, z1), (x2, y1, z2), (x1, y2, z2),
                (x2, y2, z2)
            ])
        
        # Trier par (z, y, x) pour privilégier les positions basses
        candidate_positions.sort(key=lambda p: (p[2], p[1], p[0]))
        
        # Essayer toutes les orientations possibles
        orientations = item.get_orientations()
        
        for x, y, z in candidate_positions:
            for dims in orientations:
                l, w, h = dims
                
                # Vérifier les limites du véhicule
                if (x + l > self.vehicle.length or
                    y + w > self.vehicle.width or
                    z + h > self.vehicle.height):
                    continue
                
                # Créer un placement temporaire
                position = Position(x, y, z, vehicle_id)
                temp_placed = PlacedItem(item, position, dims)
                
                # Vérifier les chevauchements
                if not any(temp_placed.overlaps(placed) for placed in vehicle_items):
                    return position, dims
        
        return None
    
    def _check_delivery_constraints(self, placements: List[PlacedItem]) -> bool:
        """Vérifie que les contraintes d'ordre de livraison sont respectées"""
        # Pour chaque véhicule, vérifier que les articles avec ordre sont accessibles
        vehicles = {}
        for placed in placements:
            vid = placed.position.vehicle_id
            if vid not in vehicles:
                vehicles[vid] = []
            vehicles[vid].append(placed)
        
        for vid, items_in_vehicle in vehicles.items():
            # Trier par ordre de livraison
            ordered_items = [p for p in items_in_vehicle if p.item.delivery_order >= 0]
            ordered_items.sort(key=lambda p: p.item.delivery_order)
            
            # Vérifier que chaque article est accessible dans l'ordre
            for i, placed in enumerate(ordered_items):
                # Un article doit être accessible depuis l'arrière du véhicule (x=0)
                # Simplifié: vérifier que les articles avec ordre inférieur ne bloquent pas
                for other in ordered_items[i+1:]:
                    if self._blocks_access(other, placed):
                        return False
        
        return True
    
    def _blocks_access(self, blocker: PlacedItem, blocked: PlacedItem) -> bool:
        """Vérifie si un article bloque l'accès à un autre (simplifié)"""
        # Article bloque si il est entre l'entrée (x=0) et l'article bloqué
        if blocker.position.x < blocked.position.x:
            bx1, by1, bz1, bx2, by2, bz2 = blocker.get_bounds()
            ax1, ay1, az1, ax2, ay2, az2 = blocked.get_bounds()
            
            # Chevauchement en y et z
            if not (by2 <= ay1 or ay2 <= by1):
                if not (bz2 <= az1 or az2 <= bz1):
                    return True
        return False
    
    def _fix_delivery_constraints(self, placements: List[PlacedItem]) -> Optional[List[PlacedItem]]:
        """Tente de réarranger pour respecter les contraintes (version simple)"""
        # Pour cette version, on retourne None si les contraintes ne sont pas respectées
        # Une version plus sophistiquée pourrait réarranger les articles
        return None
    
    def _count_vehicles(self, placements: List[PlacedItem]) -> int:
        """Compte le nombre de véhicules utilisés"""
        if not placements:
            return 0
        return max(p.position.vehicle_id for p in placements) + 1
    
    def _local_search(self, start_time: float, verbose: bool) -> bool:
        """Recherche locale pour améliorer la solution"""
        improved = False
        iteration = 0
        max_iterations = 100
        
        while iteration < max_iterations:
            if time.time() - start_time > self.time_limit * 0.9:
                break
            
            iteration += 1
            current_improved = False
            
            # Voisinage 1: Déplacer un article vers un autre véhicule
            current_improved |= self._try_move_to_other_vehicle()
            
            # Voisinage 2: Échanger deux articles entre véhicules
            if not current_improved:
                current_improved |= self._try_swap_between_vehicles()
            
            if current_improved:
                improved = True
            else:
                break  # Optimum local atteint
        
        return improved
    
    def _try_move_to_other_vehicle(self) -> bool:
        """Essaie de déplacer un article vers un autre véhicule"""
        # Identifier le véhicule le moins rempli
        vehicles = {}
        for placed in self.best_solution:
            vid = placed.position.vehicle_id
            if vid not in vehicles:
                vehicles[vid] = []
            vehicles[vid].append(placed)
        
        if len(vehicles) < 2:
            return False
        
        # Essayer de vider le véhicule le moins rempli
        least_filled = min(vehicles.keys(), key=lambda v: len(vehicles[v]))
        
        for item_to_move in vehicles[least_filled]:
            for target_vid in vehicles.keys():
                if target_vid == least_filled:
                    continue
                
                # Essayer de placer l'article dans le véhicule cible
                result = self._find_position_in_vehicle(
                    item_to_move.item, vehicles[target_vid], target_vid
                )
                
                if result:
                    position, dims = result
                    # Créer une nouvelle solution
                    new_solution = [p for p in self.best_solution if p != item_to_move]
                    new_solution.append(PlacedItem(item_to_move.item, position, dims))
                    
                    # Vérifier si on a réduit le nombre de véhicules
                    new_num_vehicles = self._count_vehicles(new_solution)
                    if new_num_vehicles < self.best_num_vehicles:
                        if self._check_delivery_constraints(new_solution):
                            self.best_solution = new_solution
                            self.best_num_vehicles = new_num_vehicles
                            return True
        
        return False
    
    def _try_swap_between_vehicles(self) -> bool:
        """Essaie d'échanger deux articles entre véhicules"""
        # Version simple: non implémentée pour l'instant
        return False
    
    def print_solution(self, placements: List[PlacedItem], num_vehicles: int):
        """Affiche la solution au format requis"""
        # Trier par véhicule puis par index d'article
        sorted_placements = sorted(placements, 
                                   key=lambda p: (p.position.vehicle_id, p.item.index))
        
        for placed in sorted_placements:
            pos = placed.position
            item = placed.item
            print(f"{pos.vehicle_id} {pos.x} {pos.y} {pos.z} "
                  f"{pos.x + item.length} {pos.y + item.width} {pos.z + item.height}")


def solve_adhoc(vehicle: Vehicle, items: List[Item], time_limit: int = 300, 
                verbose: bool = False) -> Tuple[str, List, int, float]:
    """
    Interface de résolution ad-hoc
    Retourne: (status, placements, nb_vehicules, temps)
    """
    solver = BinPacking3DAdHoc(vehicle, items, time_limit)
    status, placements, num_vehicles, solve_time = solver.solve(verbose)
    
    if verbose:
        if status == "SAT":
            print(f"\n✓ Solution trouvée!", file=sys.stderr)
            print(f"  Nombre de véhicules: {num_vehicles}", file=sys.stderr)
            print(f"  Temps de résolution: {solve_time:.2f}s", file=sys.stderr)
        else:
            print(f"\n✗ Pas de solution trouvée", file=sys.stderr)
            print(f"  Temps écoulé: {solve_time:.2f}s", file=sys.stderr)
    
    return status, placements, num_vehicles, solve_time
