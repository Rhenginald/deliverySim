def hrs_to_minutes(hh: int, mm: int) -> int:
    """
    Converts hours and minutes into total minutes since midnight.

    Internal representation of time throughout the simulation uses integer minutes
    to simplify comparison and arithmetic.
    """
    return hh * 60 + mm


def minutes_to_hrs(total_mins: int) -> str:
    """
    Converts total minutes since midnight into HH:MM (24-hour) format.

    Used for presenting simulation results in a human-readable form.
    """
    mins = int(total_mins)
    hh = mins // 60
    mm = mins % 60
    return f"{hh:02}:{mm:02}"


def parse_time(time_string: str) -> int:
    """
    Parses a HH:MM time string into total minutes since midnight.

    Raises:
        ValueError: if the input cannot be parsed into a valid time.
    """
    parts = time_string.strip().split(":")
    return hrs_to_minutes(int(parts[0]), int(parts[1]))