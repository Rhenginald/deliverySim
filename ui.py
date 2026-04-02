import time_utils


def sim_query():
    """
    Collects and validates user input for simulation execution.

    Prompts the user for:
    - A query time (24-hour format), used to determine how far the
      simulation should run
    - A target package ID, where 0 indicates a full system report

    Returns:
        tuple[int, int]: (query_time in minutes, target package ID)
    """

    # Prompt until a valid time is entered and successfully parsed
    while True:
        query_time_input = input(
            "What time would you like to see results for? Enter time in 24-hr format (e.g., 13:00 for 1pm) "
            "\nTo see the results after all deliveries, use 17:00. "
        ).strip()

        try:
            query_time = time_utils.parse_time(query_time_input)
            break
        except ValueError:
            print("Please enter a valid time format: HH:MM")

    # Prompt until a valid package ID (0–40) is entered
    while True:
        target_input = input("Enter package ID or 0 for all packages: ").strip()

        try:
            target = int(target_input)
        except ValueError:
            print("Please enter an integer (1-40 or 0 for all packages): ")
            continue

        if 0 <= target <= 40:
            break
        else:
            print("Out of range. Enter 1-40, or 0 for all packages.")

    return query_time, target