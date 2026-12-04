from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Point:
    x: int
    y: int


def read_input(path: Path) -> set[Point]:
    points: set[Point] = set()
    with path.open() as inp:
        for y, line in enumerate(inp):
            for x, element in enumerate(line.rstrip("\r\n")):
                if element == "#":
                    points.add(Point(x, y))
    return points


def count_grid_squares_from_top_left(origin: Point, points: set[Point]) -> int:
    count = 0
    for candidate in points:
        if candidate.y == origin.y and candidate.x > origin.x:
            side = candidate.x - origin.x
            if (
                Point(origin.x, origin.y + side) in points
                and Point(candidate.x, origin.y + side) in points
            ):
                count += 1
    return count


def count_rotated_squares_from_top(origin: Point, points: set[Point]) -> int:
    count = 0
    for second in points:
        if second.y > origin.y and second.x < origin.x:
            dy = second.y - origin.y
            dx = origin.x - second.x
            third = Point(second.x + dy, second.y + dx)
            if third in points:
                fourth = Point(third.x + dx, third.y - dy)
                if fourth in points:
                    count += 1
    return count


def count_squares(points: set[Point], include_rotated: bool) -> int:
    total = 0
    for origin in points:
        total += count_grid_squares_from_top_left(origin, points)
        if include_rotated:
            total += count_rotated_squares_from_top(origin, points)
    return total


def run_tests(testdir: Path) -> None:
    if not testdir.exists():
        return

    for part in sorted(testdir.iterdir()):
        if not part.is_dir():
            continue
        include_rotated = part.name == "part2"
        for subdir in sorted(part.iterdir()):
            if not subdir.is_dir():
                continue
            expected = int(subdir.name)
            for file in sorted(subdir.glob("input*")):
                points = read_input(file)
                result = count_squares(points, include_rotated=include_rotated)
                if result == expected:
                    print(f"{file} -> good")
                else:
                    print(f"{file} -> expected {expected}, got {result}")
                    print(file.read_text(), end="")


def main() -> None:
    run_tests(Path("tests"))

    puzzle_points = read_input(Path("input"))
    plain_only = count_squares(puzzle_points, include_rotated=False)
    all_including_rotated = count_squares(puzzle_points, include_rotated=True)

    print(f"1. Only plain squares: {plain_only}")
    print(f"2. All including rotated: {all_including_rotated}")


if __name__ == "__main__":
    main()
