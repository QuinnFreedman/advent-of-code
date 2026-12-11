from typing import Iterable, Sequence
import heapq
from dataclasses import dataclass
from heapq import heappush, heappop
import math
import colorsys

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


def pretty_print_level(grid: Grid[bool], path: list[Vec2D] | None = None):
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


def pretty_print_distance_field(walls: Grid[bool], distances: Grid[int]):
    # Used as a heuristic for A-star
    # I could also just use a simple euclidean distance, but a more accurate
    # heuristic should mean faster solutions (less trying wrong paths)
    # assumes each tile only connects to one goal (which is true)
    max_cost = max(distances[p] for p in distances.keys())
    for p in walls.keys():
        if walls[p]:
            print("▒▒", end="")
        else:
            text = str(distances[p]).rjust(2)[-2:]
            h = distances[p] / max_cost
            s = 0.8
            v = 0.4
            (r, g, b) = [int(x * 255) for x in colorsys.hsv_to_rgb(h, s, v)]
            print(
                f"\033[48;2;{r};{g};{b}m{text}\033[0m",
                end="",
            )
        if p.x == walls.width - 1:
            print()


def a_star(grid: Grid[bool], start: Vec2D, end: Vec2D) -> list[Vec2D] | None:
    @dataclass(frozen=True)
    class AStarHeapEntry:
        point: Vec2D
        heuristic_cost: float

        def __lt__(self, other):
            return self.heuristic_cost < other.heuristic_cost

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


def precompute_optimistic_distances(region: Region) -> Grid[int]:
    distances = Grid.init(region.grid.width, region.grid.height, lambda _: -1)

    for _, end in region.starts_and_ends:
        queue = [end]
        distances[end] = 0

        while queue:
            p = queue.pop()
            for delta in DIRECTIONS.values():
                neighbor = p + delta
                if neighbor not in region.grid or region.grid[neighbor]:
                    continue

                cost = distances[p] + 1
                if distances[neighbor] != -1 and distances[neighbor] <= cost:
                    continue

                distances[neighbor] = cost
                queue.append(neighbor)

    return distances


def a_star_all(region: Region) -> list[Direction] | None:
    @dataclass(frozen=True)
    class AStarHeapEntry:
        positions: Sequence[Vec2D]
        heuristic_cost: float

        def __lt__(self, other):
            return self.heuristic_cost < other.heuristic_cost

    @dataclass(frozen=True)
    class StateInfo:
        cost: int
        instruction: Direction | None
        prev_state: Sequence[Vec2D] | None

    distance_field = precompute_optimistic_distances(region)

    def move_all_robots(positions: Sequence[Vec2D], delta: Vec2D) -> Sequence[Vec2D]:
        new_positions = []
        for p in positions:
            new = p + delta
            if new in region.grid and not region.grid[new]:
                new_positions.append(new)
            else:
                new_positions.append(p)

        return tuple(new_positions)

    starts = tuple(x[0] for x in region.starts_and_ends)
    destinations = [x[1] for x in region.starts_and_ends]

    def heuristic_distance(state: Sequence[Vec2D]):
        return max(distance_field[p] for p in state)

    visited: dict[Sequence[Vec2D], StateInfo] = {}
    visited[starts] = StateInfo(0, None, None)

    completed_state = None

    queue = []
    heappush(queue, AStarHeapEntry(starts, 0))

    while queue and not completed_state:
        state = heappop(queue)
        state_info = visited[state.positions]
        for direction, delta in DIRECTIONS.items():
            new_state = move_all_robots(state.positions, delta)
            new_cost = state_info.cost + 1

            if new_state in visited and visited[new_state].cost <= new_cost:
                continue

            visited[new_state] = StateInfo(new_cost, direction, state.positions)

            if all(a == b for (a, b) in zip(new_state, destinations)):
                completed_state = new_state
                break

            h = heuristic_distance(new_state)
            heappush(queue, AStarHeapEntry(new_state, new_cost + h))

    if not completed_state:
        return None

    move_sequence = []
    state = completed_state
    while state:
        info = visited[state]
        if info.instruction:
            move_sequence.append(info.instruction)
        state = info.prev_state

    return list(reversed(move_sequence))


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
        pretty_print_level(region.grid, all_paths)

    return length


def get_length_product_broadcast(regions):
    return math.prod(len(a_star_all(r)) for r in regions)


def get_length_product(regions):
    return math.prod(get_length(r) for r in regions)


assert get_length(test_regions[0]) == 28
assert get_length(test_regions[1]) == 36
assert get_length(test_regions[2]) == 48
assert get_length_product(test_regions) == 48384

assert len(a_star_all(test_regions[0])) == 21
assert len(a_star_all(test_regions[1])) == 16
assert len(a_star_all(test_regions[2])) == 34


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            file_input = f.read()

        regions = parse(file_input)
        product = get_length_product(regions)
        print("Part 1:", product)
        product = get_length_product_broadcast(regions)
        print("Part 2:", product)
