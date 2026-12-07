from collections.abc import Callable
from math import isqrt
from pathlib import Path
from random import choice


def read_input(path: Path) -> dict[int, set[int]]:
    raw_connections: dict[int, set[int]] = {}
    with open(path) as inp:
        for line in inp:
            line = line.strip()
            if not line:
                continue
            first_str, others_str = line.split("-")
            first_light = int(first_str)
            other_lights = {int(x) for x in others_str.split(",")}
            raw_connections.setdefault(first_light, set()).update(other_lights)
    return raw_connections


def build_undirected_graph(raw_connections: dict[int, set[int]]) -> dict[int, set[int]]:
    all_lights = set(raw_connections.keys())
    for neighbors in raw_connections.values():
        all_lights.update(neighbors)

    graph: dict[int, set[int]] = {light: set() for light in all_lights}
    for light, neighbors in raw_connections.items():
        graph[light].update(neighbors)
        for neighbor in neighbors:
            graph[neighbor].add(light)
    return graph


placed = set()


def walk_edge(
    graph: dict[int, set[int]],
    start_light: int,
    start_x: int,
    start_y: int,
    dx: int,
    dy: int,
) -> dict[tuple[int, int], int]:
    edge = {}
    current = start_light
    x, y = start_x, start_y

    while True:
        edge[(x, y)] = current
        placed.add(current)

        if len(graph[current]) == 2:
            break

        next_light = next(
            n for n in graph[current] if n not in placed and len(graph[n]) < 4
        )
        current = next_light
        x += dx
        y += dy

    return edge


input_path = Path("input")
raw = read_input(input_path)
graph = build_undirected_graph(raw)
side_len = isqrt(len(graph))
corners = [key for key, val in graph.items() if len(val) == 2]
# print(corners)
corner_start = choice(corners)
n1, n2 = tuple(graph[corner_start])
placed.add(corner_start)

horizontal_edge = walk_edge(graph, n1, 1, 0, 1, 0)
vertical_edge = walk_edge(graph, n2, 0, 1, 0, 1)
# print(horizontal_edge)
# print(vertical_edge)
# print(placed)


def build_full_grid(
    graph: dict[int, set[int]],
    grid: dict[tuple[int, int], int],
    side_len: int,
) -> dict[tuple[int, int], int]:

    for y in range(1, side_len):
        for x in range(1, side_len):
            above = grid[(x, y - 1)]
            left = grid[(x - 1, y)]

            candidates = (graph[above] & graph[left]) - placed
            light = next(iter(candidates))

            grid[(x, y)] = light
            placed.add(light)

    return grid


incomplete_grid = horizontal_edge | vertical_edge
grid = build_full_grid(graph, incomplete_grid, side_len)
# print(grid)
center_idx = side_len // 2
print(grid[(center_idx, center_idx)])
grid_inverted = {v: k for k, v in grid.items()}
print(grid_inverted[1])
print(grid_inverted[2])
print(grid_inverted[3])
# The light with ID 1 goes at coordinates 47,30.
# The light with ID 2 goes at coordinates 29,59.
# The light with ID 3 goes at coordinates 56,35.


def square_symmetries() -> list[Callable[[int, int], tuple[int, int]]]:
    # All 8 rigid symmetries of a square grid: 4 rotations x (no flip or horizontal flip).
    transforms: list[Callable[[int, int], tuple[int, int]]] = []
    for flip in (False, True):
        for rot in range(4):

            def make_fn(
                do_flip: bool, turns: int
            ) -> Callable[[int, int], tuple[int, int]]:
                def apply(x: int, y: int) -> tuple[int, int]:
                    px, py = (-x, y) if do_flip else (x, y)
                    for _ in range(turns):
                        px, py = -py, px
                    return px, py

                return apply

            transforms.append(make_fn(flip, rot))
    return transforms


def orient_and_map(
    local_coords: dict[int, tuple[int, int]],
    targets: dict[int, tuple[int, int]],
    query_id: int,
) -> tuple[int, int]:
    anchors = sorted(targets.keys())
    a1, a2, a3 = anchors[0], anchors[1], anchors[2]

    lx1, ly1 = local_coords[a1]
    lx2, ly2 = local_coords[a2]
    lx3, ly3 = local_coords[a3]

    tx1, ty1 = targets[a1]
    tx2, ty2 = targets[a2]
    tx3, ty3 = targets[a3]

    dlx_12, dly_12 = lx2 - lx1, ly2 - ly1
    dlx_13, dly_13 = lx3 - lx1, ly3 - ly1

    dtx_12, dty_12 = tx2 - tx1, ty2 - ty1
    dtx_13, dty_13 = tx3 - tx1, ty3 - ty1

    for sym in square_symmetries():
        if sym(dlx_12, dly_12) == (dtx_12, dty_12) and sym(dlx_13, dly_13) == (
            dtx_13,
            dty_13,
        ):
            rx1, ry1 = sym(lx1, ly1)
            off_x = tx1 - rx1
            off_y = ty1 - ry1

            if all(
                (
                    sym(local_coords[k][0], local_coords[k][1])[0] + off_x,
                    sym(local_coords[k][0], local_coords[k][1])[1] + off_y,
                )
                == targets[k]
                for k in anchors
            ):
                qx, qy = sym(*local_coords[query_id])
                return qx + off_x, qy + off_y

    raise ValueError("No valid square symmetry matched the anchor coordinates.")


local_coords = {light_id: coord for coord, light_id in grid.items()}
target_anchors = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35),
}
final_2026 = orient_and_map(local_coords, target_anchors, 2026)
print(final_2026)
