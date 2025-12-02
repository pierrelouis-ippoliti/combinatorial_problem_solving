import sys
import time

from src.common import (
    Item,
    Vehicle,
    PlacedItem,
    check_delivery_constraints,
    count_vehicles,
    VehicleSpaceManager,
)


class BinPacking3DAdHoc:
    """
    Ad-hoc solver for 3D bin packing problem
    """
    
    def __init__(self, vehicle: Vehicle, items: list[Item], time_limit: int = 300):
        self.vehicle = vehicle
        self.items = items
        self.n_items = len(items)
        self.time_limit = time_limit
        
        # Estimation of the maximum number of vehicles
        # based on total volume of items and vehicle volume
        total_volume = sum(item.volume for item in items)
        self.max_vehicles = min(self.n_items, (total_volume + vehicle.volume - 1) // vehicle.volume + 1)
        
        self.best_solution: list[PlacedItem] | None = None
        self.best_num_vehicles = float('inf')
        self.vehicle_managers: list[VehicleSpaceManager] = []
    
    def solve(self, verbose: bool = False) -> tuple[str, list[PlacedItem], int, float]:
        """
        Solve the problem with an ad-hoc approach
        Returns: (status, placements, num_vehicles, time)
        """
        start_time = time.time()
        
        if verbose:
            print("Ad-hoc solving in progress...", file=sys.stderr)
            print(f"  Items: {self.n_items}", file=sys.stderr)
            print(f"  Vehicle volume: {self.vehicle.volume}", file=sys.stderr)
        
        # Phase 1: Construction with FFD heuristic (First Fit Decreasing)
        initial_solution = self._construct_ffd()
        
        if initial_solution is None:
            return ("UNSAT", [], 0, time.time() - start_time)
        
        self.best_solution = initial_solution
        self.best_num_vehicles = count_vehicles(initial_solution)
        
        if verbose:
            print(f"  Initial solution (FFD): {self.best_num_vehicles} vehicles", file=sys.stderr)
        
        # Phase 2: Local search (if time available)
        elapsed = time.time() - start_time
        if elapsed < self.time_limit * 0.8:
            improved = self._local_search(start_time, verbose)
            if verbose and improved:
                print(f"  After local search: {self.best_num_vehicles} vehicles", file=sys.stderr)
        
        solve_time = time.time() - start_time
        
        if self.best_solution:
            return ("SAT", self.best_solution, self.best_num_vehicles, solve_time)
        else:
            return ("UNSAT", [], 0, solve_time)
    
    def _construct_ffd(self) -> list[PlacedItem] | None:
        """Construction with First Fit Decreasing using shared space partitioning."""

        sorted_items = sorted(self.items, key=lambda x: x.volume, reverse=True)
        self.vehicle_managers = []
        placements: list[PlacedItem] = []

        for item in sorted_items:
            placed = self._place_in_existing_vehicle(item)
            if placed is None:
                placed = self._open_new_vehicle(item)
            if placed is None:
                return None
            placements.append(placed)

        # Check delivery order constraints
        if not check_delivery_constraints(placements):
            # Try to rearrange to satisfy constraints
            placements = self._fix_delivery_constraints(placements)
            if placements is None:
                return None
        
        return placements
    
    def _place_in_existing_vehicle(self, item: Item) -> PlacedItem | None:
        for manager in self.vehicle_managers:
            placed = manager.try_place(item)
            if placed is not None:
                return placed
        return None

    def _open_new_vehicle(self, item: Item) -> PlacedItem | None:
        if len(self.vehicle_managers) >= self.max_vehicles:
            return None
        if not self.vehicle.can_fit(item):
            return None
        manager = VehicleSpaceManager(self.vehicle, len(self.vehicle_managers))
        self.vehicle_managers.append(manager)
        return manager.try_place(item)
    
    def _fix_delivery_constraints(self, placements: list[PlacedItem]) -> list[PlacedItem] | None:
        """
        Try to rearrange to satisfy constraints (simple version)
        """
        # For this version, return None if constraints are not met
        # A more sophisticated version could rearrange items
        return None
    
    def _local_search(self, start_time: float, verbose: bool) -> bool:
        """
        Local search to improve the solution
        """
        improved = False
        iteration = 0
        max_iterations = 100
        
        while iteration < max_iterations:
            if time.time() - start_time > self.time_limit * 0.9:
                break
            
            iteration += 1
            current_improved = False
            
            # Neighborhood 1: Move an item to another vehicle
            current_improved |= self._try_move_to_other_vehicle()
            
            # Neighborhood 2: Swap two items between vehicles
            if not current_improved:
                current_improved |= self._try_swap_between_vehicles()
            
            if current_improved:
                improved = True
            else:
                break  # Local optimum reached
        
        return improved
    
    def _try_move_to_other_vehicle(self) -> bool:
        """Try to move an item to another vehicle"""
        # Identify the least filled vehicle
        vehicles = {}
        for placed in self.best_solution:
            vid = placed.position.vehicle_id
            if vid not in vehicles:
                vehicles[vid] = []
            vehicles[vid].append(placed)
        
        if len(vehicles) < 2:
            return False
        
        # Try to empty the least filled vehicle
        least_filled = min(vehicles.keys(), key=lambda v: len(vehicles[v]))
        
        for item_to_move in vehicles[least_filled]:
            for target_vid in vehicles.keys():
                if target_vid == least_filled:
                    continue
                
                target_repack = self._repack_vehicle_items(
                    [p.item for p in vehicles[target_vid]] + [item_to_move.item],
                    target_vid,
                )
                if target_repack is None:
                    continue

                remaining_source_items = [p.item for p in vehicles[least_filled] if p is not item_to_move]
                if remaining_source_items:
                    source_repack = self._repack_vehicle_items(remaining_source_items, least_filled)
                    if source_repack is None:
                        continue
                else:
                    source_repack = []

                updates = {
                    least_filled: source_repack,
                    target_vid: target_repack,
                }
                new_solution = self._apply_vehicle_updates(self.best_solution, updates)
                new_num_vehicles = count_vehicles(new_solution)
                if new_num_vehicles < self.best_num_vehicles and check_delivery_constraints(new_solution):
                    self.best_solution = new_solution
                    self.best_num_vehicles = new_num_vehicles
                    return True
        
        return False
    
    def _try_swap_between_vehicles(self) -> bool:
        """Try to swap two items between vehicles"""
        # Simple version: not implemented yet
        return False

    def _repack_vehicle_items(self, items: list[Item], vehicle_id: int) -> list[PlacedItem] | None:
        """Rebuild a vehicle layout using the shared space manager."""

        manager = VehicleSpaceManager(self.vehicle, vehicle_id)
        new_placements: list[PlacedItem] = []
        for item in sorted(items, key=lambda it: it.volume, reverse=True):
            placed = manager.try_place(item)
            if placed is None:
                return None
            new_placements.append(placed)
        return new_placements

    def _apply_vehicle_updates(
        self,
        base_solution: list[PlacedItem],
        updates: dict[int, list[PlacedItem]],
    ) -> list[PlacedItem]:
        updated_ids = set(updates.keys())
        new_solution = [p for p in base_solution if p.position.vehicle_id not in updated_ids]
        for vid in sorted(updated_ids):
            new_solution.extend(updates[vid])
        return new_solution
    
    def print_solution(self, placements: list[PlacedItem], num_vehicles: int):
        """Print the solution in the required format"""
        # Sort by vehicle then by item index
        sorted_placements = sorted(placements, 
                                   key=lambda p: (p.position.vehicle_id, p.item.index))
        
        for placed in sorted_placements:
            pos = placed.position
            item = placed.item
            print(f"{pos.vehicle_id} {pos.x} {pos.y} {pos.z} "
                  f"{pos.x + item.length} {pos.y + item.width} {pos.z + item.height}")


def solve_adhoc(vehicle: Vehicle, items: list[Item], time_limit: int = 300, 
                verbose: bool = False) -> tuple[str, list, int, float]:
    """
    Ad-hoc resolution interface
    Returns: (status, placements, num_vehicles, time)
    """
    solver = BinPacking3DAdHoc(vehicle, items, time_limit)
    status, placements, num_vehicles, solve_time = solver.solve(verbose)
    
    if verbose:
        if status == "SAT":
            print(f"\n✓ Solution found!", file=sys.stderr)
            print(f"  Number of vehicles: {num_vehicles}", file=sys.stderr)
            print(f"  Solve time: {solve_time:.2f}s", file=sys.stderr)
        else:
            print(f"\n✗ No solution found", file=sys.stderr)
            print(f"  Elapsed time: {solve_time:.2f}s", file=sys.stderr)
    
    return status, placements, num_vehicles, solve_time
