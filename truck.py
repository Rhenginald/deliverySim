"""
Represents a delivery truck within the routing simulation.

Encapsulates mutable state required for route execution, allowing each
truck to be simulated independently.
"""

class Truck:
    def __init__(self, truck_no, max_weight=450):
        self.truck_no = truck_no

        # Time tracked in minutes since start of day
        self.departure_time = 8 * 60
        self.current_time = 8 * 60

        # Current delivery location (hub at initialization)
        self.current_location = "4001 South 700 East"

        self.mileage = 0.0
        self.package_ids = []

        # Capacity constraint
        self.max_weight = max_weight
        self.current_weight = 0.0