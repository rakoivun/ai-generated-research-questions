"""Check the C++ algorithm against direct set iteration for small rings.
Usage: python verify.py ./boolean_decay
"""
import csv
import subprocess
import sys
from fractions import Fraction

exe = sys.argv[1] if len(sys.argv) > 1 else './boolean_decay'
for n in (4, 6, 8, 10, 12):
    size = 1 << n
    def step(x):
        a = (x >> 1) | ((x & 1) << (n - 1))
        b = (x >> 2) | ((x & 3) << (n - 2))
        return x ^ (a & b)
    states = set(range(size))
    counts = [size]
    while True:
        nxt = {step(x) for x in states}
        if nxt == states:
            break
        states = nxt
        counts.append(len(states))
    rows = list(csv.reader(subprocess.check_output([exe, str(n)], text=True).splitlines()))
    missing = size - counts[1]
    def count(t):
        return counts[min(t, len(counts)-1)]
    for row in rows:
        if row[0] == 'START':
            assert int(row[3]) == missing, row
        elif row[0] == 'CURVE':
            t = int(Fraction(row[2]) * size / missing)
            assert int(row[3]) == t and int(row[4]) == count(t), row
        elif row[0] == 'HALF':
            t = int(row[2])
            assert count(t) <= size//2 < count(t-1), row
            assert int(row[3]) == count(t), row
        elif row[0] == 'END':
            assert int(row[2]) == len(counts)-1 and int(row[3]) == counts[-1], row
    print(f'n={n}: exact agreement')
