import re
import time
from functools import cache
from pathlib import Path

import sympy as sp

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


def solve_axis(parsed: list[tuple], axis: int, target: str) -> int:
    t0 = time.perf_counter()
    axis_label = "x" if axis == 0 else "y"

    names: set[str] = set()
    for kind, *args in parsed:
        if kind == "at":
            names.add(args[0])
        elif kind == "between":
            names.update(args)
        elif kind == "from":
            names.update((args[0], args[3]))

    ordered_names = sorted(names)
    syms = {name: sp.Symbol(f"{name}_{axis_label}") for name in ordered_names}
    eqs = []

    for kind, *args in parsed:
        if kind == "at":
            loc, cx, cy = args
            eqs.append(sp.Eq(syms[loc], cx if axis == 0 else cy))
        elif kind == "between":
            mid, left, right = args
            eqs.append(sp.Eq(2 * syms[mid] - syms[left] - syms[right], 0))
        elif kind == "from":
            loc, dx, dy, origin = args
            delta = dx if axis == 0 else dy
            eqs.append(sp.Eq(syms[loc] - syms[origin], delta))

    print(
        f"[{axis_label}] Built {len(eqs)} equations over {len(syms)} symbols "
        f"({time.perf_counter() - t0:.2f}s) — running linsolve...",
        flush=True,
    )

    t1 = time.perf_counter()
    sol_set = sp.linsolve(eqs, [syms[n] for n in ordered_names])
    print(
        f"[{axis_label}] linsolve done in {time.perf_counter() - t1:.2f}s", flush=True
    )

    sol_tuple = next(iter(sol_set))
    idx = ordered_names.index(target)
    val = sol_tuple[idx]

    if getattr(val, "free_symbols", None):
        raise ValueError(f"{target}_{axis_label} is underdetermined: {val}")

    return int(val)


def solve_target_sympy(path: Path, target: str = "X") -> Coord:
    parsed = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line:
            continue
        if m := AT_RE.fullmatch(line):
            parsed.append(("at", m[1], int(m[2]), int(m[3])))
        elif m := BETWEEN_RE.fullmatch(line):
            parsed.append(("between", m[1], m[2], m[3]))
        elif m := FROM_RE.fullmatch(line):
            parsed.append(("from", m[1], int(m[2]), int(m[3]), m[4]))
        else:
            raise ValueError(f"Unrecognized line: {line!r}")

    x = solve_axis(parsed, axis=0, target=target)
    y = solve_axis(parsed, axis=1, target=target)
    return (x, y)


input_path = Path("input")
rules = parse_rules(input_path)
print("SHOVEL:", rules("SHOVEL"), flush=True)

x_coord = solve_target_sympy(input_path, "X")
print("X:", x_coord, flush=True)
