# Delivery Routing Simulation

## Overview

This project simulates a package delivery system with multiple trucks operating under real-world constraints such as delivery deadlines, delayed package availability, and vehicle capacity limits.

The system models delivery operations as a time-based simulation. Given a user-defined query time, the program executes routing logic up to that point and returns a snapshot of package statuses (e.g., at hub, en route, delivered).

Routing decisions are made using a greedy, deadline-aware heuristic that prioritizes time-sensitive deliveries while minimizing travel distance.

---

## Features

* Time-based simulation with queryable system state
* Deadline-aware routing strategy
* Support for delayed package availability
* Truck capacity constraints and multi-dispatch handling
* Custom hash table implementation for package storage
* CLI interface for querying package status

---

## Project Structure

* `main.py` – Entry point and simulation orchestration
* `routing.py` – Core routing and delivery logic
* `packages_table.py` – Custom hash table implementation
* `package.py` – Package data model
* `truck.py` – Truck state representation
* `time_utils.py` – Time parsing and formatting utilities
* `ui.py` – User input interface
* `distance_matrix.csv` – Distance data between addresses
* `package_data.csv` – Package dataset

---

## Requirements

* Python 3.10+
* No external dependencies required

---

## Running the Project

### 1. Download the Repository

Download and extract the project ZIP.

---

### 2. Run the Simulation

```bash
python main.py
```

---

### 3. Provide Input

You will be prompted for:

#### Query Time

Enter a time in 24-hour format:

```
13:00   # 1:00 PM
```

To see the final state after all deliveries:

```
17:00
```

#### Package Selection

* Enter `0` to view all packages
* Enter a package ID (1–40) to view a single package

---

## Example Usage

```
What time would you like to see results for? 13:00
Enter package ID or 0 for all packages: 0
```

Output includes:

* Package status at the selected time
* Delivery timestamps (if delivered)
* Total mileage across all trucks

---

## Design Notes

* **Time Representation**
  All time values are stored as integer minutes since midnight to simplify comparisons and simulation logic.

* **Routing Strategy**
  A greedy heuristic is used:

  * Earliest deadline prioritized first
  * Distance used as a tie-breaker

  This approach provides strong performance without requiring full route optimization.

* **Simulation Model**
  The system halts execution once the next delivery would exceed the requested query time. This allows accurate “snapshot” queries at any point in the day.

---

## Limitations

* Routing is heuristic-based and does not guarantee globally optimal routes
* Package loading (dispatch assignment) is predefined rather than dynamically optimized
* Single-user CLI interface (no persistent state or multi-user support)

---

## Future Improvements

* Dynamic load balancing across trucks
* More advanced routing algorithms (e.g., TSP approximations)
* Visualization of delivery routes
* Web-based interface for interactive queries

---
