"""Common data structures and helpers shared across solvers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence, Optional, Tuple


@dataclass(frozen=True)
class Position:
    """3D anchor position inside a specific vehicle."""

    x: int
    y: int
    z: int
    vehicle_id: int


class Item:
    """Represent an object to be loaded into a vehicle."""

    def __init__(self, length: int, width: int, height: int, delivery_order: int, index: int):
        self.length = length
        self.width = width
        self.height = height
        self.delivery_order = delivery_order
        self.index = index
        self.volume = length * width * height

    def get_orientations(self) -> List[tuple[int, int, int]]:
        """Return all 6 possible orientations (l, w, h)."""

        l, w, h = self.length, self.width, self.height
        unique = {
            (l, w, h),
            (l, h, w),
            (w, l, h),
            (w, h, l),
            (h, l, w),
            (h, w, l),
        }
        return list(unique)

    def __repr__(self) -> str:
        return (
            f"Item(index={self.index}, dims={self.length}×{self.width}×{self.height}, "
            f"delivery={self.delivery_order}, volume={self.volume})"
        )


class PlacedItem:
    """Store item, orientation and absolute position."""

    def __init__(self, item: Item, position: Position, dimensions: tuple[int, int, int] | None = None):
        self.item = item
        self.position = position
        self.dimensions = dimensions or (item.length, item.width, item.height)

    def get_bounds(self) -> tuple[int, int, int, int, int, int]:
        x0, y0, z0 = self.position.x, self.position.y, self.position.z
        l, w, h = self.dimensions
        return x0, y0, z0, x0 + l, y0 + w, z0 + h

    def overlaps(self, other: "PlacedItem") -> bool:
        if self.position.vehicle_id != other.position.vehicle_id:
            return False
        ax0, ay0, az0, ax1, ay1, az1 = self.get_bounds()
        bx0, by0, bz0, bx1, by1, bz1 = other.get_bounds()

        separated = (
            ax1 <= bx0
            or bx1 <= ax0
            or ay1 <= by0
            or by1 <= ay0
            or az1 <= bz0
            or bz1 <= az0
        )
        return not separated


class Vehicle:
    """Represent a vehicle available for transport."""

    def __init__(self, length: int, width: int, height: int):
        self.length = length
        self.width = width
        self.height = height
        self.volume = length * width * height

    def can_fit(self, item: Item) -> bool:
        """Check if an item can fit in the vehicle (with rotation)."""

        item_dims = sorted([item.length, item.width, item.height])
        vehicle_dims = sorted([self.length, self.width, self.height])
        return all(idim <= vdim for idim, vdim in zip(item_dims, vehicle_dims))

    def __repr__(self) -> str:
        return f"Vehicle(dims={self.length}×{self.width}×{self.height}, volume={self.volume})"


class Solution:
    """Represent a solution to the bin packing problem."""

    def __init__(
        self,
        status: str,
        items: List[PlacedItem] | None = None,
        num_vehicles: int = 0,
        solve_time: float = 0.0,
        objective: float = 0.0,
    ):
        self.status = status
        self.items = items or []
        self.num_vehicles = num_vehicles
        self.solve_time = solve_time
        self.objective = objective

    def is_feasible(self) -> bool:
        return self.status == "SAT"

    def __repr__(self) -> str:
        if self.is_feasible():
            return (
                f"Solution(status={self.status}, vehicles={self.num_vehicles}, "
                f"items={len(self.items)}, time={self.solve_time:.2f}s)"
            )
        return f"Solution(status={self.status})"


<<<<<<< HEAD
def validate_constraints(vehicle: Vehicle, items: list[Item]) -> bool:
    """
    Vérifie que les données respectent les contraintes du problème.
    Affiche des avertissements si les contraintes ne sont pas respectées.
    
    Contraintes:
    20 ≤ L ≤ 400, 20 ≤ W ≤ 210, 20 ≤ H ≤ 220
    1 ≤ M ≤ 1000
    10 ≤ Li ≤ 500, 10 ≤ Wi ≤ 500, 10 ≤ Hi ≤ 500
    -1 ≤ Di ≤ 1000
    """
    import sys
    
    valid = True
    
    # Vérification du véhicule
    if not (20 <= vehicle.length <= 400):
        print(f"Warning: Vehicle length {vehicle.length} out of bounds [20, 400]", file=sys.stderr)
        valid = False
    if not (20 <= vehicle.width <= 210):
        print(f"Warning: Vehicle width {vehicle.width} out of bounds [20, 210]", file=sys.stderr)
        valid = False
    if not (20 <= vehicle.height <= 220):
        print(f"Warning: Vehicle height {vehicle.height} out of bounds [20, 220]", file=sys.stderr)
        valid = False
        
    # Vérification du nombre d'articles
    M = len(items)
    if not (1 <= M <= 1000):
        print(f"Warning: Number of items {M} out of bounds [1, 1000]", file=sys.stderr)
        valid = False
        
    # Vérification des articles
    for item in items:
        if not (10 <= item.length <= 500):
            print(f"Warning: Item {item.index} length {item.length} out of bounds [10, 500]", file=sys.stderr)
            valid = False
        if not (10 <= item.width <= 500):
            print(f"Warning: Item {item.index} width {item.width} out of bounds [10, 500]", file=sys.stderr)
            valid = False
        if not (10 <= item.height <= 500):
            print(f"Warning: Item {item.index} height {item.height} out of bounds [10, 500]", file=sys.stderr)
            valid = False
        if not (-1 <= item.delivery_order <= 1000):
            print(f"Warning: Item {item.index} delivery order {item.delivery_order} out of bounds [-1, 1000]", file=sys.stderr)
            valid = False
            
    return valid
=======
def count_vehicles(placements: Sequence[PlacedItem]) -> int:
    """Return the number of vehicles referenced in the placements."""

    if not placements:
        return 0
    return max(p.position.vehicle_id for p in placements) + 1


def blocks_access(blocker: PlacedItem, blocked: PlacedItem) -> bool:
    """Return True if blocker sits between the door (x=0) and the blocked item."""

    if blocker.position.vehicle_id != blocked.position.vehicle_id:
        return False
    if blocker.position.x >= blocked.position.x:
        return False

    bx0, by0, bz0, bx1, by1, bz1 = blocker.get_bounds()
    ax0, ay0, az0, ax1, ay1, az1 = blocked.get_bounds()
    overlap_y = not (by1 <= ay0 or ay1 <= by0)
    overlap_z = not (bz1 <= az0 or az1 <= bz0)
    return overlap_y and overlap_z


def check_delivery_constraints(placements: Sequence[PlacedItem]) -> bool:
    """Ensure ordered items can be unloaded respecting delivery sequence."""

    vehicles: Dict[int, List[PlacedItem]] = {}
    for placed in placements:
        vehicles.setdefault(placed.position.vehicle_id, []).append(placed)

    for items in vehicles.values():
        ordered = [p for p in items if p.item.delivery_order >= 0]
        ordered.sort(key=lambda p: p.item.delivery_order)
        for idx, current in enumerate(ordered):
            for later in ordered[idx + 1 :]:
                if blocks_access(later, current):
                    return False
    return True


@dataclass
class Space:
    """Axis-aligned free box inside a vehicle."""

    x: int
    y: int
    z: int
    length: int
    width: int
    height: int

    @property
    def volume(self) -> int:
        return self.length * self.width * self.height

    def can_fit(self, dims: Sequence[int]) -> bool:
        l, w, h = dims
        return l <= self.length and w <= self.width and h <= self.height

    def split(self, dims: Sequence[int]) -> List["Space"]:
        """Split the current space around a placed box."""

        l, w, h = dims
        new_spaces: List[Space] = []

        remaining_x = self.length - l
        if remaining_x > 0:
            new_spaces.append(
                Space(self.x + l, self.y, self.z, remaining_x, self.width, self.height)
            )

        remaining_y = self.width - w
        if remaining_y > 0:
            new_spaces.append(Space(self.x, self.y + w, self.z, l, remaining_y, self.height))

        remaining_z = self.height - h
        if remaining_z > 0:
            new_spaces.append(Space(self.x, self.y, self.z + h, l, w, remaining_z))

        return new_spaces

    def contains(self, other: "Space") -> bool:
        return (
            self.x <= other.x
            and self.y <= other.y
            and self.z <= other.z
            and self.x + self.length >= other.x + other.length
            and self.y + self.width >= other.y + other.width
            and self.z + self.height >= other.z + other.height
        )


class VehicleSpaceManager:
    """Maintain free spaces and placements inside a vehicle using guillotine splits."""

    def __init__(self, vehicle: Vehicle, vehicle_id: int):
        self.vehicle = vehicle
        self.vehicle_id = vehicle_id
        self.free_spaces: List[Space] = [
            Space(0, 0, 0, vehicle.length, vehicle.width, vehicle.height)
        ]
        self.placements: List[PlacedItem] = []

    def try_place(self, item: Item) -> Optional[PlacedItem]:
        candidate = self._select_space(item)
        if candidate is None:
            return None

        space_index, orientation = candidate
        space = self.free_spaces.pop(space_index)
        position = Position(space.x, space.y, space.z, self.vehicle_id)
        placed = PlacedItem(item, position, orientation)

        self.free_spaces.extend(space.split(orientation))
        self._prune_spaces()
        self._sort_spaces()

        self.placements.append(placed)
        return placed

    def _select_space(self, item: Item) -> Optional[Tuple[int, Tuple[int, int, int]]]:
        best: Optional[Tuple[int, Tuple[int, int, int]]] = None
        best_score = None

        for idx, space in enumerate(self.free_spaces):
            if space.volume == 0:
                continue
            for dims in item.get_orientations():
                if not space.can_fit(dims):
                    continue
                waste = space.volume - dims[0] * dims[1] * dims[2]
                priority = (space.z, space.y, space.x)
                score = (waste, priority)
                if best_score is None or score < best_score:
                    best_score = score
                    best = (idx, dims)

        return best

    def _prune_spaces(self) -> None:
        filtered: List[Space] = []
        for space in self.free_spaces:
            if min(space.length, space.width, space.height) <= 0:
                continue
            contained = False
            for other in self.free_spaces:
                if space is other:
                    continue
                if other.contains(space):
                    contained = True
                    break
            if not contained:
                filtered.append(space)
        self.free_spaces = filtered

    def _sort_spaces(self) -> None:
        self.free_spaces.sort(key=lambda sp: (sp.volume, -sp.z, -sp.y, -sp.x), reverse=True)


__all__ = [
    "Position",
    "Item",
    "PlacedItem",
    "Vehicle",
    "Solution",
    "count_vehicles",
    "blocks_access",
    "check_delivery_constraints",
    "Space",
    "VehicleSpaceManager",
]
>>>>>>> 55e90d0 (fix: refactor (+ modular))
