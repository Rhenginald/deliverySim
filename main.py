"""
Entry point and simulation orchestration for the routing system.

This module initializes package and distance data, creates delivery trucks,
runs the simulation up to the user-selected query time, and prints either
a system-wide or single-package status snapshot.
"""

from truck import Truck
import time_utils
import packages_table
import csv
import routing
from ui import sim_query
from status import DELAYED, DELIVERED
from pathlib import Path
from package import Package

HUB_ADDRESS = "4001 South 700 East"
BASE_DIR = Path(__file__).resolve().parent


def main():
    """
    Runs the routing simulation through the requested query time and
    displays the resulting package status report.
    """
    query_time, target = sim_query()

    # The simulation begins at 8:00 AM; earlier queries produce no state changes.
    if query_time < 8 * 60:
        print("No results to show. Exiting program.")
        return

    addresses, distances, packages, total_miles = initialize_system()

    truck1 = Truck(1)
    truck2 = Truck(2)
    truck3 = Truck(3)

    # Each truck is simulated independently using its assigned dispatches.
    for truck in [truck1, truck2, truck3]:
        send_truck(truck, packages, addresses, distances, query_time)

    total_miles = truck1.mileage + truck2.mileage + truck3.mileage

    if target == 0:
        print(f"\nStatus report for all packages at {time_utils.minutes_to_hrs(query_time)}")
        print("\nPackage | Status     | Address                                | Deadline | Truck | Delivery Time")
        print("-" * 100)

        for package in sorted(packages.all_packages(), key=lambda p: p.package_id):
            print(
                f"{package.package_id:<7} | "
                f"{package.status:<10} | "
                f"{package.address:<38} | "
                f"{time_utils.minutes_to_hrs(package.deadline):<8} | "
                f"{str(package.assigned_truck):<5} | "
                f"{time_utils.minutes_to_hrs(package.delivery_time)}"
            )

        print(f"\nTotal Mileage: {total_miles:.2f}")

    else:
        package = packages.lookup(target)

        print(f"\nStatus report for package {target} at {time_utils.minutes_to_hrs(query_time)}")
        print(f"Package {package.package_id}")
        print(f"Address: {package.address}, {package.city}, {package.zip_code}")
        print(f"Deadline: {time_utils.minutes_to_hrs(package.deadline)}")
        print(f"Weight: {package.weight}")
        print(f"Status: {package.status}")
        print(f"Delivered at: {time_utils.minutes_to_hrs(package.delivery_time)}")


def send_truck(truck, packages, addresses, distances, query_time):
    """
    Runs sequential dispatches for a truck until no additional dispatch can
    be loaded or completed within the query window.
    """
    dispatch_no = 1

    while True:
        loaded = load_dispatch(truck, dispatch_no, packages, query_time)
        if not loaded:
            break

        completed = routing.route_truck(truck, packages, addresses, distances, query_time)
        if not completed:
            break

        dispatch_no += 1


def load_package_on_truck(package, truck):
    """
    Adds a package to the truck and updates its active load weight.

    Raises an error if the load would exceed the truck's configured capacity.
    """
    if truck.current_weight + package.weight > truck.max_weight:
        raise RuntimeError(
            f"Truck {truck.truck_no} exceeds capacity during loading. Reconfigure loading assignments."
        )

    truck.package_ids.append(package.package_id)
    truck.current_weight += package.weight


def load_dispatch(truck, dispatch_number, packages_table, query_time):
    """
    Loads all packages assigned to a specific truck dispatch.

    Departure time is adjusted to the latest package availability time so that
    delayed packages are not loaded before they are eligible to leave the hub.
    """
    truck.package_ids.clear()
    truck.current_weight = 0

    dispatch_packages = []

    for package in packages_table.all_packages():
        if package.assigned_truck != truck.truck_no:
            continue
        if package.dispatch_number != dispatch_number:
            continue
        if package.status == DELIVERED:
            continue

        dispatch_packages.append(package)

    total_weight = sum(pkg.weight for pkg in dispatch_packages)

    # Validate the dispatch as a whole before any package is loaded onto the truck.
    if total_weight > truck.max_weight:
        raise RuntimeError(
            f"Dispatch {dispatch_number} exceeds capacity for truck {truck.truck_no}. "
            f"Weight = {total_weight}, Max = {truck.max_weight}"
        )

    if not dispatch_packages:
        return False

    truck.departure_time = truck.current_time
    for package in dispatch_packages:
        if package.available_at > truck.departure_time:
            truck.departure_time = package.available_at

    # If the truck cannot leave before the requested snapshot time, stop the simulation here.
    if truck.departure_time > query_time:
        return False

    for package in dispatch_packages:
        load_package_on_truck(package, truck)

    return True


def import_distance_matrix(filename=BASE_DIR / "distance_matrix.csv"):
    """
    Loads the full distance matrix and corresponding address list from CSV.

    Returns:
        tuple[list[str], list[list[float]]]: address list and square distance matrix
    """
    with open(filename, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))

        addresses = [cell.strip() for cell in rows[0][1:]]
        n = len(addresses)
        distances = [[0.0] * n for _ in range(n)]

        for i in range(n):
            row = rows[i + 1]
            for j in range(n):
                distances[i][j] = float(row[j + 1])

        return addresses, distances


def import_packages(filename=BASE_DIR / "package_data.csv"):
    """
    Loads package records from CSV and stores them in the custom hash table.
    """
    table = packages_table.HashTable(capacity=40)

    with open(filename, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            package_id = int(row[0])
            address = row[1].strip()
            city = row[2].strip()
            state = row[3].strip()
            zip_code = row[4].strip()
            deadline = int(time_utils.parse_time(row[5].strip())) if row[5].strip() else 17 * 60
            weight = int(row[6])
            required_truck = int(row[8]) if row[8].strip() else None
            notes = row[7].strip() if row[7] else None
            available_at = int(time_utils.parse_time(row[9].strip())) if row[9].strip() else 8 * 60
            assigned_truck = int(row[10])
            dispatch_number = int(row[11])

            package = Package(
                package_id=package_id,
                address=address,
                city=city,
                state=state,
                zip_code=zip_code,
                deadline=deadline,
                weight=weight,
                available_at=available_at,
                required_truck=required_truck,
                notes=notes,
                assigned_truck=assigned_truck,
                dispatch_number=dispatch_number
            )

            table.insert(package)

        return table


def initialize_system():
    """
    Builds the initial simulation state from imported data.

    Packages that are not available at the start of day are marked as delayed
    before route execution begins.
    """
    addresses, distances = import_distance_matrix()
    packages = import_packages()
    total_miles = 0.0

    for package in packages.all_packages():
        if package.available_at > 8 * 60:
            package.status = DELAYED

    return addresses, distances, packages, total_miles


if __name__ == "__main__":
    main()