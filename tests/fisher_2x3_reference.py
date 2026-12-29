"""Enumerate labelled assignments, independently of the table weights."""
from collections import Counter
from itertools import combinations

def report(first, second):
    labels = [i for i in range(3) for _ in range(first[i] + second[i])]
    tables = Counter(tuple(row.count(i) for i in range(3))
                     for row in combinations(labels, sum(first)))
    tail = sum(weight for weight in tables.values() if weight <= tables[first])
    print(first, second, len(tables), tail, sum(tables.values()))

report((5, 1, 0), (0, 2, 4))
report((0, 3, 0), (3, 0, 3))
report((1, 1, 1), (1, 1, 1))
report((1, 4, 2), (3, 2, 0))
report((0, 0, 0), (0, 0, 0))
