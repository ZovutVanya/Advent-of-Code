from collections.abc import Iterable


def product(values: Iterable[float]) -> float:
    total = 1
    for v in values:
        total *= v
    return total


with open("input") as f:
    counts = {}
    for line in f:
        num = int(line)
        counts[num] = counts.get(num, 0) + 1

by_freq_asc = sorted((cnt, item) for item, cnt in counts.items())

print(product(item for _, item in by_freq_asc[-3:]))  # part 1
print(product(item for _, item in by_freq_asc[:3]))  # part 2
