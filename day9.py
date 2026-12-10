from typing import Tuple, List, TypeAlias
from enum import Enum
from dataclasses import dataclass


@dataclass
class Vec2D:
    x: int
    y: int

    def __add__(self, other):
        return Vec2D(self.x + other.x, self.y + other.y)

    def as_tuple(self):
        return (self.x, self.y)

    def __repr__(self):
        return f"<{self.x},{self.y}>"

    def __str__(self):
        return f"<{self.x},{self.y}>"


class Grid[T]:
    @staticmethod
    def init(width, height, initialize=lambda p: None):
        data = []
        for y in range(height):
            data.append([])
            for x in range(width):
                data[y].append(initialize(Vec2D(x, y)))
        return Grid(data)

    def __init__(self, data: list[list[T]]):
        self.data = data
        self.height = len(data)
        self.width = len(data[0])

    def __getitem__(self, key: Vec2D | tuple[int, int]) -> T:
        if isinstance(key, Vec2D):
            x = key.x
            y = key.y
        else:
            x, y = key

        return self.data[y][x]

    def __setitem__(self, key: Vec2D | tuple[int, int], value: T):
        if isinstance(key, Vec2D):
            x = key.x
            y = key.y
        else:
            x, y = key

        self.data[y][x] = value

    def keys(self):
        for y in range(self.height):
            for x in range(self.width):
                yield Vec2D(x, y)


class Direction(Enum):
    N = "N"
    E = "E"
    S = "S"
    W = "W"


N = Direction.N
E = Direction.E
S = Direction.S
W = Direction.W


def parse(string: str) -> Grid:
    lookup = {
        "|": (N, S),
        "-": (E, W),
        "J": (N, W),
        "L": (N, E),
        "7": (S, W),
        "F": (S, E),
        "#": (),
        ".": None,
    }

    data = [[lookup[c] for c in s] for s in string.splitlines() if s]
    return Grid(data)


DIRECTIONS: dict[Direction, Vec2D] = {
    N: Vec2D(0, -1),
    S: Vec2D(0, 1),
    E: Vec2D(1, 0),
    W: Vec2D(-1, 0),
}
OPPOSITE: dict[Direction, Direction] = {N: S, S: N, E: W, W: E}


def get_options(board: Grid, point: Vec2D):
    strict = set()
    open = set()

    for direction, delta in DIRECTIONS.items():
        p = point + delta
        if p.x < 0 or p.x >= board.width or p.y < 0 or p.y >= board.height:
            continue
        if board[p] is None:
            open.add(direction)
        elif OPPOSITE[direction] in board[p]:
            strict.add(direction)
            open.add(direction)

    all_options = [
        (N, S),
        (E, W),
        (N, W),
        (N, E),
        (S, W),
        (S, E),
    ]

    valid_options = []
    for option in all_options:
        ds = set(option)
        if ds.issubset(open) and not strict.difference(ds):
            valid_options.append(option)

    return valid_options


def greedy_solve(grid: Grid):
    has_updated = True
    while has_updated:
        has_updated = False
        for p in grid.keys():
            if grid[p] == None:
                options = get_options(grid, p)
                if len(options) == 1:
                    has_updated = True
                    grid[p] = options[0]


def remove(pair, item):
    if pair[0] == item:
        return pair[1]
    return pair[0]


def search(grid):
    known = Grid.init(grid.width, grid.height, lambda p: grid[p] is not None)
    visited_from = Grid.init(
        grid.width,
        grid.height,
    )
    tried = Grid.init(grid.width, grid.height, lambda _: set())

    target_length = 0
    for p in grid.keys():
        if grid[p] != ():
            target_length += 1

    # print("looking for path of length", target_length)

    starting_pos = Vec2D(0, 0)
    current_pos = starting_pos
    path_length = 1

    while True:
        # debug_print(grid, current_pos)
        # input()
        came_from = visited_from[current_pos]
        if known[current_pos]:
            options = [grid[current_pos]]
        else:
            options = get_options(grid, current_pos)

        # print("options:", [PRETTY_PRINT_LOOKUP[o] for o in options])

        selected_cell = None
        for option in options:
            if option in tried[current_pos]:
                # print(f"  skipping option {PRETTY_PRINT_LOOKUP[option]} -- already tried")
                continue
            selected_cell = option
            move_direction = next(
                dir
                for dir in selected_cell
                if DIRECTIONS[dir] + current_pos != visited_from[current_pos]
            )
            delta = DIRECTIONS[move_direction]
            move_to = current_pos + delta
            if move_to == starting_pos:
                if path_length == target_length:
                    # print(f"looped back to start with path length {path_length}. done.")
                    # grid[current_pos] = selected_cell
                    return
                else:
                    # print(f"  skipping option {PRETTY_PRINT_LOOKUP[option]} -- loops back to start")
                    selected_cell = None
                    continue

        # print(f"selected option: {PRETTY_PRINT_LOOKUP[selected_cell]}")

        if selected_cell is not None:
            # print(f"move: {move_direction}")
            # print("got here from:", visited_from[current_pos])
            grid[current_pos] = selected_cell
            tried[current_pos].add(selected_cell)
            visited_from[current_pos + delta] = current_pos
            current_pos += delta
            path_length += 1
        else:
            if not known[current_pos]:
                grid[current_pos] = None
            tried[current_pos].clear()
            roll_back_to = visited_from[current_pos]
            # print(f"no valid options, rolling back to {roll_back_to}")
            visited_from[current_pos] = None
            current_pos = roll_back_to
            path_length -= 1
        # input()


def calculate_cost(grid):
    cost_table = {
        (N, S): 2,
        (E, W): 3,
        (S, E): 5,
        (S, W): 7,
        (N, E): 11,
        (N, W): 13,
        (): 0,
        None: 0,
    }
    cost = 0
    for p in grid.keys():
        cost += cost_table[grid[p]] * (1 + p.y + 1000 * p.x)
    return cost


PRETTY_PRINT_LOOKUP = {
    (N, S): "│",
    (E, W): "─",
    (N, W): "┘",
    (N, E): "└",
    (S, W): "┐",
    (S, E): "┌",
    (): "▒",
    None: "･",
}


def pretty_print(grid):
    for line in grid.data:
        print("".join(PRETTY_PRINT_LOOKUP[x] for x in line))


def debug_print(grid, highlight):
    for y in range(grid.height):
        for x in range(grid.width):
            if (x, y) == highlight.as_tuple():
                print(f"\033[46m{PRETTY_PRINT_LOOKUP[grid[x, y]]}\033[0m", end="")
            else:
                print(PRETTY_PRINT_LOOKUP[grid[x, y]], end="")
        print()


micro_test = parse("""
F-7
|#|
L-J
""")
assert calculate_cost(micro_test) == 50104

test_board = parse("""
...#..
......
F...F.
L..7..
......
...#..
""")

greedy_solve(test_board)
search(test_board)
assert calculate_cost(test_board) == 662985

large_test = parse("""
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
""")

greedy_solve(large_test)
assert calculate_cost(large_test) == 1853455
search(large_test)
assert calculate_cost(large_test) == 2663193

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            file_input = f.read()

        grid = parse(file_input)
        greedy_solve(grid)
        print("Part 1:", calculate_cost(grid))
        search(grid)
        print("Part 2", calculate_cost(grid))
        pretty_print(grid)
