import math
import re
from heapq import heappop, heappush

from astar import a_star
from grid_utils import *


class RoomGraph:
    def __init__(self, distances: dict[tuple[Direction, Direction], int]):
        self.distances = distances

    def __getitem__(self, key: tuple[Direction, Direction]) -> int | None:
        key = tuple(sorted(key))
        return self.distances.get(key, None)

    def __repr__(self):
        return f"RoomGraph({self.distances})"


class Room:
    def __init__(
        self,
        label: str,
        mundane: Grid[bool],
        recursive: Grid[str],
    ):
        self.label = label
        self.mundane = mundane
        self.recursive = recursive


def solve(rooms: dict[str, Room]):
    graphs = {}
    for room in rooms.values():
        graphs[(room.label, 0)] = solve_room(room.mundane, True)
    for depth in range(1, 10):
        for room in rooms.values():
            graphs[(room.label, depth)] = solve_recursive_room(
                room.label, rooms, graphs, depth
            )
    return graphs


def solve_recursive_room(
    room_label: str,
    rooms: dict[str, Room],
    graphs: dict[tuple[str, int], RoomGraph],
    level: int,
):
    room = rooms[room_label]
    grid = Grid.init(
        room.recursive.width,
        room.recursive.height,
        lambda p: graphs[(room.recursive[p], level - 1)],
    )
    return solve_room(grid, False)


def solve_room(grid: Grid, is_mundane: bool) -> RoomGraph:
    start_points = {
        N: Vec2D(grid.width // 2, 0),
        S: Vec2D(grid.width // 2, grid.height - 1),
        E: Vec2D(grid.width - 1, grid.height // 2),
        W: Vec2D(0, grid.height // 2),
    }

    distances = {}

    for start in DIRECTIONS:
        for end in DIRECTIONS:
            if start == end:
                continue
            if is_mundane:
                path = a_star(grid, start_points[start], start_points[end])
                if path:
                    distances[tuple(sorted((start, end)))] = len(path)
            else:
                distance = a_star_graph(
                    grid,
                    (start_points[start], start),
                    (start_points[end], end),
                )
                if distance:
                    distances[tuple(sorted((start, end)))] = distance

    return RoomGraph(distances)


def a_star_graph(
    grid: Grid[RoomGraph],
    start: tuple[Vec2D, Direction],
    end: tuple[Vec2D, Direction],
) -> int | None:
    @dataclass(frozen=True)
    class AStarHeapEntry:
        cell: Vec2D
        edge: Direction
        heuristic_cost: float

        def __lt__(self, other):
            return self.heuristic_cost < other.heuristic_cost

    def distance_to_end(v: Vec2D, d: Direction):
        end_vec, end_dir = end
        delta = (end_vec + DIRECTIONS[end_dir]) - (v + DIRECTIONS[d])
        return math.sqrt(delta.x**2 + delta.y**2)

    def canonical(cell: Vec2D, edge: Direction) -> tuple[Vec2D, Direction]:
        if edge == S and cell + DIRECTIONS[S] in grid:
            return (cell + DIRECTIONS[S], N)
        if edge == E and cell + DIRECTIONS[E] in grid:
            return (cell + DIRECTIONS[E], W)

        return (cell, edge)

    visited: dict[
        tuple[Vec2D, Direction], tuple[int, tuple[Vec2D, Direction] | None]
    ] = {}
    visited[canonical(*start)] = (0, None)
    queue = [AStarHeapEntry(*start, distance_to_end(*start))]

    while queue:
        location = heappop(queue)
        assert (location.cell, location.edge) == canonical(location.cell, location.edge)
        if (location.cell, location.edge) == canonical(*end):
            break

        neighbor_cell = location.cell + DIRECTIONS[location.edge]
        neighbor_edge = OPPOSITE[location.edge]

        cost, _ = visited[(location.cell, location.edge)]
        for current_cell, current_edge in [
            (location.cell, location.edge),
            (neighbor_cell, neighbor_edge),
        ]:
            if current_cell not in grid:
                continue
            room = grid[current_cell]

            for edge in DIRECTIONS:
                point = canonical(current_cell, edge)
                if point == canonical(location.cell, location.edge):
                    continue

                distance_to_edge = room[current_edge, edge]
                if distance_to_edge is None:
                    continue

                new_cost = cost + distance_to_edge
                if point in visited and visited[point][0] < new_cost:
                    continue

                visited[point] = (new_cost, (location.cell, location.edge))

                h_cost = new_cost + distance_to_end(*point)
                heappush(queue, AStarHeapEntry(*point, h_cost))

    if end in visited:
        length, _ = visited[end]
        return length


def parse_grid(string, transform=lambda x: x):
    data = []
    for line in string.splitlines():
        data.append([transform(x) for x in line])
    return Grid(data)


def parse(input_text) -> dict[str, Room]:
    pattern = r'Room "([0-9a-zA-Z])":\n+((?:[0-9a-zA-Z]+\n)+)\n+((?:[#.]+\n)+)'
    matches = re.findall(pattern, input_text)
    rooms = {}
    for match in matches:
        label, recursive, mundane = match
        rooms[label] = Room(
            label,
            parse_grid(mundane, lambda x: x == "#"),
            parse_grid(recursive),
        )
    return rooms


test_input = """
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""


def pretty_print_grid(grid: Grid[bool]):
    for line in grid.data:
        print("".join("▒" if cell else "･" for cell in line))


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 1:
        rooms = parse(test_input)
        for room in rooms.values():
            print("Room", room.label)
            pretty_print_grid(room.mundane)
            print()
        graphs = solve(rooms)
        assert graphs[("T", 1)][(E, W)] - 1 == 40
        assert graphs[("T", 9)][(E, W)] - 1 == 19472200
    else:
        with open(sys.argv[1]) as f:
            file_input = f.read()
            rooms = parse(file_input)
            graphs = solve(rooms)
            print("Part 1:", graphs[("T", 9)][(E, W)] - 1)
