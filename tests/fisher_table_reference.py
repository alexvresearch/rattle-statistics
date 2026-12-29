"""Independent reference for tiny fixed-margin tables.

Label individual slots by row and enumerate distinct permutations of column
labels over the slots. The frequencies of the resulting tables are weights.
"""
from collections import Counter
from itertools import permutations
from math import factorial, prod


def reference(rows):
    widths = list(map(len, rows))
    assert len(rows) >= 2 and min(widths) == max(widths) >= 2
    sizes = list(map(sum, rows))
    counts = list(map(sum, zip(*rows)))
    labels = [i for i, count in enumerate(counts) for _ in range(count)]
    frequencies = Counter()
    for placement in set(permutations(labels)):
        cells = []
        offset = 0
        for size in sizes:
            row = placement[offset:offset + size]
            cells.extend(row.count(i) for i in range(len(counts)))
            offset += size
        frequencies[tuple(cells)] += 1
    observed = frequencies[sum(rows, ())]
    assert observed > 0
    tail = sum(weight for weight in frequencies.values() if weight <= observed)
    total = sum(frequencies.values())
    assert total == factorial(len(labels)) // prod(map(factorial, counts))
    return len(frequencies), tail, total


if __name__ == "__main__":
    for table in [
        ((2, 0, 0), (0, 2, 0), (0, 0, 2)),
        ((2, 1, 0), (0, 2, 1), (1, 0, 2)),
        ((0, 0, 2), (1, 2, 0), (1, 0, 0)),
        ((2, 1, 0, 0), (0, 0, 1, 2)),
        ((0, 0, 0), (0, 2, 0), (0, 0, 2)),
        ((0, 0, 0), (0, 0, 0)),
    ]:
        print(table, reference(table))
