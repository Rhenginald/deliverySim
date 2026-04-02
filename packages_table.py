from package import Package


class HashTable:
    """
    Hash table for storing Package objects keyed by package_id.

    Uses separate chaining for collision handling and provides
    average O(1) insertion and lookup performance.
    """

    def __init__(self, capacity: int = 101):
        """
        Initializes the hash table with a fixed number of buckets.

        A prime-sized capacity is used to reduce collision frequency.
        """
        self.capacity = capacity
        self.table = [[] for _ in range(self.capacity)]

    def _hash(self, key: int) -> int:
        """Maps a package ID to its corresponding bucket index."""
        return key % self.capacity

    def insert(self, package: Package) -> None:
        """
        Inserts or replaces a package in the table.

        If a package with the same ID already exists, its value is updated.
        """
        index = self._hash(package.package_id)
        bucket = self.table[index]

        for pair in bucket:
            if pair[0] == package.package_id:
                pair[1] = package
                return

        bucket.append([package.package_id, package])

    def lookup(self, package_id: int) -> Package | None:
        """
        Retrieves a package by ID.

        Returns None if the package is not present.
        """
        index = self._hash(package_id)
        bucket = self.table[index]

        for pair in bucket:
            if pair[0] == package_id:
                return pair[1]

        return None

    def update_status(self, package_id: int, status: str, delivery_time=None) -> None:
        """
        Updates the status and optional delivery time of a package.

        Used during simulation to reflect delivery progress.
        """
        package = self.lookup(package_id)
        if package is not None:
            package.status = status
            package.delivery_time = delivery_time

    def all_packages(self) -> list[Package]:
        """
        Returns all stored packages as a flat list.

        Primarily used for reporting and iteration across the full dataset.
        """
        packages = []
        for bucket in self.table:
            for _, package in bucket:
                packages.append(package)
        return packages