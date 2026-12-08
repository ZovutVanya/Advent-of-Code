import re
from functools import cache
from pathlib import Path

type Coord = tuple[int, int]

AT_RE = re.compile(r"([A-Z]+) is at (\d+),(\d+)")
BETWEEN_RE = re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)")
FROM_RE = re.compile(r"([A-Z]+) is ([-+]\d+),([-+]\d+) from ([A-Z]+)")


def parse_rules(path: Path):
    resolvers = {}

    @cache
    def resolve(name: str) -> Coord:
        return resolvers[name]()

    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line:
            continue

        if m := AT_RE.fullmatch(line):
            coord = (int(m[2]), int(m[3]))
            resolvers[m[1]] = lambda c=coord: c
        elif match := BETWEEN_RE.fullmatch(line):
            mid, first, second = match[1], match[2], match[3]

            if "X" in (first, second):
                other = second if first == "X" else first
                resolvers["X"] = lambda m=mid, o=other: (
                    2 * resolve(m)[0] - resolve(o)[0],
                    2 * resolve(m)[1] - resolve(o)[1],
                )
            else:
                resolvers[mid] = lambda a=first, b=second: (
                    (resolve(a)[0] + resolve(b)[0]) // 2,
                    (resolve(a)[1] + resolve(b)[1]) // 2,
                )
        elif m := FROM_RE.fullmatch(line):
            dx, dy, origin = int(m[2]), int(m[3]), m[4]
            resolvers[m[1]] = lambda o=origin, ox=dx, oy=dy: (
                resolve(o)[0] + ox,
                resolve(o)[1] + oy,
            )
        else:
            raise ValueError(f"Unrecognized line: {line!r}")

    return resolve


input_path = Path("input")
# input_path = Path("input_example")
rules = parse_rules(input_path)
print(rules("SHOVEL"))
