from dataclasses import dataclass
from status import AT_HUB


@dataclass
class Package:
    """
    Represents a delivery package within the routing simulation.

    Stores static attributes (address, deadline, weight) as well as
    dynamic state updated during execution (status, delivery time,
    truck assignment). Time values are stored in minutes since start of day.
    """

    package_id: int
    address: str
    city: str
    state: str
    zip_code: str

    weight: int
    dispatch_number: int

    deadline: int = 17 * 60
    available_at: int = 8 * 60

    # Optional constraints
    required_truck: int | None = None
    assigned_truck: int | None = None

    # Simulation state
    status: str = AT_HUB
    delivery_time: int | None = None

    # Additional notes or special handling instructions
    notes: str = ""