import heapq
from dataclasses import dataclass
from heapq import heappush, heappop
import math

from grid_utils import *


@dataclass
class Region:
    grid: Grid[bool]
    starts_and_ends: list[tuple[Vec2D, Vec2D]]


def parse(input_text: str) -> list[Region]:
    chunks = [[]]
    lines = input_text.splitlines()
    for line in lines:
        if line:
            chunks[-1].append(line)
        elif chunks[-1]:
            chunks.append([])

    if not chunks[-1]:
        chunks.pop()

    regions = []
    for chunk in chunks:
        starts = []
        ends = []
        data = []
        for y, line in enumerate(chunk):
            data.append([])
            for x, char in enumerate(line):
                if char == "#":
                    data[-1].append(True)
                elif char == ".":
                    data[-1].append(False)
                elif char == "@":
                    data[-1].append(False)
                    starts.append(Vec2D(x, y))
                elif char == "S":
                    data[-1].append(False)
                    ends.append(Vec2D(x, y))
                else:
                    print(f"unexpected character: '{char}'")
                    return []
        # NOTE: this assumes we see all starts and ends in order, but that seems to be the case
        regions.append(Region(Grid(data), list(zip(starts, ends))))

    return regions


def pretty_print(grid: Grid[bool], path: list[Vec2D] | None = None):
    path_points = set(path or [])
    for p in grid.keys():
        if p in path_points:
            char = "•"
        elif grid[p]:
            char = "▒"
        else:
            char = " "
        print(char, end="")
        if p.x == grid.width - 1:
            print()


@dataclass
class AStarHeapEntry:
    point: Vec2D
    heuristic_cost: float

    def __lt__(self, other):
        return self.heuristic_cost < other.heuristic_cost


def a_star(grid: Grid[bool], start: Vec2D, end: Vec2D) -> list[Vec2D] | None:
    visited: Grid[tuple[int, Direction | None] | None] = Grid.init(
        grid.width, grid.height, lambda _: None
    )

    def distance_to_end(v: Vec2D):
        delta = end - v
        return math.sqrt(delta.x**2 + delta.y**2)

    visited[start] = (0, None)

    queue = [AStarHeapEntry(start, distance_to_end(start))]
    done = False

    while queue and not done:
        p = heappop(queue).point
        cost, came_from = visited[p]
        for direction, delta in DIRECTIONS.items():
            if direction == came_from:
                continue
            neighbor = p + delta
            if grid[neighbor]:
                continue

            if visited[neighbor] and visited[neighbor][0] <= cost + 1:
                continue

            visited[neighbor] = (cost + 1, OPPOSITE[direction])

            if neighbor == end:
                done = True
                break

            h_cost = cost + 1 + distance_to_end(neighbor)
            heappush(queue, AStarHeapEntry(neighbor, h_cost))

    if not done:
        return None

    path = []
    p = end
    while p:
        path.append(p)
        dir = visited[p][1]
        if dir:
            p = p + DIRECTIONS[dir]
        else:
            p = None

    return list(reversed(path))


test_regions = parse("""
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################""")


def get_length(region, debug=False):
    all_paths = []
    length = 0
    for start, end in region.starts_and_ends:
        path = a_star(region.grid, start, end)
        assert path is not None
        length += len(path) - 1
        if debug:
            all_paths.extend(path)

    if debug:
        pretty_print(region.grid, all_paths)

    return length


def get_length_product(regions):
    return math.prod(get_length(r) for r in regions)


assert get_length(test_regions[0]) == 28
assert get_length(test_regions[1]) == 36
assert get_length(test_regions[2]) == 48
assert get_length_product(test_regions) == 48384


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            file_input = f.read()

        regions = parse(file_input)
        product = get_length_product(regions)
        print("Part 1:", product)
