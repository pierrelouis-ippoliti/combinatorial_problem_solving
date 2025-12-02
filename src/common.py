"""
Classes communes pour les solveurs de bin packing 3D.
Partagées entre CP-SAT et MILP.
"""

from typing import Optional


class Item:
    """Représente un article à charger dans un véhicule"""
    
    def __init__(self, length: int, width: int, height: int, delivery_order: int, index: int):
        """
        Args:
            length: Longueur de l'article (cm)
            width: Largeur de l'article (cm)
            height: Hauteur de l'article (cm)
            delivery_order: Ordre de livraison (-1 si pas d'ordre)
            index: Identifiant unique de l'article
        """
        self.length = length
        self.width = width
        self.height = height
        self.delivery_order = delivery_order
        self.index = index
        self.volume = length * width * height
    
    def __repr__(self):
        return (f"Item(index={self.index}, dims={self.length}×{self.width}×{self.height}, "
                f"delivery={self.delivery_order}, volume={self.volume})")


class Vehicle:
    """Représente un véhicule disponible pour le transport"""
    
    def __init__(self, length: int, width: int, height: int):
        """
        Args:
            length: Longueur du véhicule (cm)
            width: Largeur du véhicule (cm)
            height: Hauteur du véhicule (cm)
        """
        self.length = length
        self.width = width
        self.height = height
        self.volume = length * width * height
    
    def can_fit(self, item: Item) -> bool:
        """Vérifie si un article peut rentrer dans le véhicule"""
        return (item.length <= self.length and 
                item.width <= self.width and 
                item.height <= self.height)
    
    def __repr__(self):
        return f"Vehicle(dims={self.length}×{self.width}×{self.height}, volume={self.volume})"


class Solution:
    """Représente une solution au problème de bin packing"""
    
    def __init__(self, status: str, items: list = None, num_vehicles: int = 0, 
                 solve_time: float = 0.0, objective: float = 0.0):
        """
        Args:
            status: 'SAT' ou 'UNSAT'
            items: Liste des placements d'articles
            num_vehicles: Nombre de véhicules utilisés
            solve_time: Temps de résolution (secondes)
            objective: Valeur de la fonction objectif
        """
        self.status = status
        self.items = items or []
        self.num_vehicles = num_vehicles
        self.solve_time = solve_time
        self.objective = objective
    
    def is_feasible(self) -> bool:
        """Vérifie si la solution est faisable"""
        return self.status == 'SAT'
    
    def __repr__(self):
        if self.is_feasible():
            return (f"Solution(status={self.status}, vehicles={self.num_vehicles}, "
                   f"items={len(self.items)}, time={self.solve_time:.2f}s)")
        return f"Solution(status={self.status})"
