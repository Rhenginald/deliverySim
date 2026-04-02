"""
Core routing and simulation logic for delivery trucks.

Implements a greedy, deadline-aware routing strategy combined with a
time-bounded simulation model. Each truck operates independently and
advances until the next action would exceed the requested query time.
"""

from status import EN_ROUTE, DELIVERED

TRUCK_SPEED = 25
HUB_ADDRESS = "4001 South 700 East"
STOP_SERVICE_MINUTES = 1


def minutes_for_distance(miles: float) -> float:
    """Convert distance (miles) to travel time (minutes) based on truck speed."""
    return (miles / TRUCK_SPEED) * 60


def address_index(addresses, address):
    """Return the index of an address in the address list."""
    for i in range(len(addresses)):
        if addresses[i] == address:
            return i
    raise ValueError(f"Address not found: {address}")


def distance_between(addresses, distances, from_address, to_address):
    """Look up the distance between two addresses using the distance matrix."""
    i = address_index(addresses, from_address)
    j = address_index(addresses, to_address)
    return distances[i][j]


def pick_next_pkg(truck, packages, addresses, distances):
    """
    Selects the next delivery target using a greedy heuristic.

    The algorithm prioritizes earliest delivery deadlines to ensure
    time-sensitive packages are delivered first. When multiple packages
    share the same deadline, the closest package is selected to minimize
    incremental travel cost.

    This approach balances deadline compliance with route efficiency
    without performing full route optimization (e.g., TSP).
    """
    next_package = None
    earliest_deadline = float("inf")
    shortest_distance = float("inf")

    for package_id in truck.package_ids:
        package = packages.lookup(package_id)
        distance = distance_between(addresses, distances, truck.current_location, package.address)

        if package.deadline < earliest_deadline:
            earliest_deadline = package.deadline
            shortest_distance = distance
            next_package = package
        elif package.deadline == earliest_deadline and distance < shortest_distance:
            shortest_distance = distance
            next_package = package

    return next_package


def dispatch_truck(truck, packages_table):
    """
    Initializes truck state at departure and marks all loaded packages as in transit.
    This represents the moment the truck leaves the hub for a given dispatch.
    """
    truck.current_time = truck.departure_time
    truck.current_location = HUB_ADDRESS
    truck.mileage = 0.0

    for package_id in truck.package_ids:
        package = packages_table.lookup(package_id)
        if package is not None:
            package.status = EN_ROUTE


def drive_to_stop(truck, to_address, addresses, distances, query_time):
    """
    Advances the truck to the next delivery location if it can be completed
    within the query time window.

    Travel time is computed from distance and includes a fixed per-stop
    service time to simulate unloading. If the move would exceed the query
    time, the simulation halts before updating state.
    """
    trip_miles = distance_between(addresses, distances, truck.current_location, to_address)
    trip_time = minutes_for_distance(trip_miles) + STOP_SERVICE_MINUTES

    if truck.current_time + trip_time > query_time:
        return False

    truck.current_time += trip_time
    truck.current_location = to_address
    truck.mileage += trip_miles

    return True


def drive_home(truck, addresses, distances, query_time):
    """Return the truck to the hub if it can do so within the query time."""
    trip_miles = distance_between(addresses, distances, truck.current_location, HUB_ADDRESS)
    trip_time = minutes_for_distance(trip_miles)

    if truck.current_time + trip_time > query_time:
        return False

    truck.current_location = HUB_ADDRESS
    truck.mileage += trip_miles
    truck.current_time += trip_time

    return True


def deliver_stop(truck, packages_table):
    """
    Delivers all packages assigned to the truck's current location.

    Updates package status and delivery time, and removes delivered packages
    from the active route. Truck load is reduced accordingly.
    """
    delivered = []

    for package_id in truck.package_ids:
        package = packages_table.lookup(package_id)
        if package is not None and package.address == truck.current_location:
            package.status = DELIVERED
            package.delivery_time = truck.current_time
            truck.current_weight -= package.weight
            delivered.append(package.package_id)

    for pid in delivered:
        truck.package_ids.remove(pid)

    return delivered


def route_truck(truck, packages_table, addresses, distances, query_time):
    """
    Executes a full dispatch cycle for a truck.

    The truck repeatedly selects and services the next delivery using the
    greedy routing strategy until all assigned packages are delivered or
    the next action would exceed the query time.

    The simulation is intentionally time-bounded, allowing the system to
    produce accurate "snapshot" states at arbitrary query times.
    """
    dispatch_truck(truck, packages_table)

    while truck.package_ids:
        package = pick_next_pkg(truck, packages_table, addresses, distances)

        if package is None:
            return True

        if drive_to_stop(truck, package.address, addresses, distances, query_time):
            deliver_stop(truck, packages_table)
        else:
            return False

    drive_home(truck, addresses, distances, query_time)
    return True