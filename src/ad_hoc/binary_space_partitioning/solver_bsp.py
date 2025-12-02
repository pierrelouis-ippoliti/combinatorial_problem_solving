import time
from typing import List, Optional, Sequence, Tuple

from src.common import (
    Item,
    Vehicle,
    PlacedItem,
    check_delivery_constraints,
    count_vehicles,
    VehicleSpaceManager,
)


class BinarySpacePartitioningSolver:
    """Simple BSP-based constructive heuristic."""

    def __init__(
        self,
        vehicle: Vehicle,
        items: Sequence[Item],
        time_limit: int = 300,
        max_vehicles: Optional[int] = None,
    ) -> None:
        self.vehicle = vehicle
        self.items = list(items)
        self.time_limit = time_limit
        self.n_items = len(items)
        total_volume = sum(item.volume for item in self.items)
        estimated = (total_volume + vehicle.volume - 1) // vehicle.volume + 1
        self.max_vehicles = max_vehicles or min(self.n_items, estimated)
        self.vehicle_managers: List[VehicleSpaceManager] = []
        self.placements: List[PlacedItem] = []

    def solve(self, verbose: bool = False) -> Tuple[str, List[PlacedItem], int, float]:
        start = time.time()
        sorted_items = self._order_items()

        for item in sorted_items:
            if time.time() - start > self.time_limit:
                return "UNSAT", [], 0, time.time() - start
            if not self.vehicle.can_fit(item):
                return "UNSAT", [], 0, time.time() - start

            placed = self._place_in_existing_vehicle(item)
            if placed is None:
                if len(self.vehicle_managers) >= self.max_vehicles:
                    return "UNSAT", [], 0, time.time() - start
                manager = VehicleSpaceManager(self.vehicle, len(self.vehicle_managers))
                self.vehicle_managers.append(manager)
                placed = manager.try_place(item)
                if placed is None:
                    return "UNSAT", [], 0, time.time() - start
            self.placements.append(placed)

        if not check_delivery_constraints(self.placements):
            return "UNSAT", [], 0, time.time() - start

        num_vehicles = count_vehicles(self.placements)
        return "SAT", self.placements, num_vehicles, time.time() - start

    def _place_in_existing_vehicle(self, item: Item) -> Optional[PlacedItem]:
        for manager in self.vehicle_managers:
            placed = manager.try_place(item)
            if placed is not None:
                return placed
        return None

    def _order_items(self) -> List[Item]:
        max_delivery = max((it.delivery_order for it in self.items if it.delivery_order >= 0), default=-1)

        def key(it: Item) -> Tuple[int, int]:
            order = it.delivery_order if it.delivery_order >= 0 else max_delivery + 1
            return (-order, -it.volume)

        return sorted(self.items, key=key)


def solve_bsp(
    vehicle: Vehicle,
    items: Sequence[Item],
    time_limit: int = 300,
    verbose: bool = False,
    max_vehicles: Optional[int] = None,
) -> Tuple[str, List[PlacedItem], int, float]:
    """
    Convenience entry point matching the other ad-hoc solver signature.
    """

    solver = BinarySpacePartitioningSolver(
        vehicle=vehicle,
        items=items,
        time_limit=time_limit,
        max_vehicles=max_vehicles,
    )
    status, placements, num_vehicles, runtime = solver.solve(verbose=verbose)

    if verbose:
        if status == "SAT":
            print(
                f"BSP heuristic packed {len(items)} items in {num_vehicles} vehicles in {runtime:.2f}s",
                flush=True,
            )
        else:
            print("BSP heuristic failed to find a complete packing.", flush=True)

    return status, placements, num_vehicles, runtime
