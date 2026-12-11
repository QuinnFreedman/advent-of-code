from typing import Tuple, List, TypeAlias
from enum import Enum
from dataclasses import dataclass
import colorsys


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

    def __contains__(self, key: Vec2D | tuple[int, int]) -> bool:
        if isinstance(key, Vec2D):
            x = key.x
            y = key.y
        else:
            x, y = key

        return x >= 0 and x < self.width and y >= 0 and y < self.height

    def keys(self):
        for y in range(self.height):
            for x in range(self.width):
                yield Vec2D(x, y)


class Direction(Enum):
    N = 1
    S = 2
    E = 3
    W = 4

    def __repr__(self):
        return self.name

    def __str__(self):
        return PRETTY_PRINT_DIR_LOOKUP[self]

    def __lt__(self, other):
        return self.value < other.value


@dataclass(frozen=True)
class Cell:
    openings: set[Direction]
    is_empty: bool

    def __repr__(self):
        return f"Cell({tuple(sorted(self.openings))}, {self.is_empty})"

    def __str__(self):
        return PRETTY_PRINT_LOOKUP[self]

    def other_direction(self, dir: Direction):
        pair = tuple(sorted(self.openings))
        assert len(pair) == 2
        if dir == pair[0]:
            return pair[1]
        return pair[0]

    def __key(self):
        (tuple(sorted(self.openings)), self.is_empty)

    def __hash__(self):
        return hash(self.__key())

    def __bool__(self):
        return not self.is_empty


N = Direction.N
E = Direction.E
S = Direction.S
W = Direction.W

NS = Cell(set((N, S)), False)
EW = Cell(set((E, W)), False)
NW = Cell(set((N, W)), False)
NE = Cell(set((N, E)), False)
SW = Cell(set((S, W)), False)
SE = Cell(set((S, E)), False)
WALL = Cell(set(), False)
EMPTY = Cell(set(), True)


PRETTY_PRINT_LOOKUP = {
    NS: "│",
    EW: "─",
    NW: "┘",
    NE: "└",
    SW: "┐",
    SE: "┌",
    WALL: "▒",
    EMPTY: "･",
}

PRETTY_PRINT_DIR_LOOKUP = {
    N: "↑",
    S: "↓",
    E: "→",
    W: "←",
}


def parse(string: str) -> Grid[Cell]:
    lookup = {
        "|": NS,
        "-": EW,
        "J": NW,
        "L": NE,
        "7": SW,
        "F": SE,
        "#": WALL,
        ".": EMPTY,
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


def get_options(board: Grid[Cell], point: Vec2D):
    strict = set()
    open = set()

    for direction, delta in DIRECTIONS.items():
        p = point + delta
        if p not in board:
            continue
        if board[p].is_empty:
            open.add(direction)
        elif OPPOSITE[direction] in sorted(board[p].openings):
            strict.add(direction)
            open.add(direction)

    all_options = [
        NS,
        EW,
        NW,
        NE,
        SW,
        SE,
    ]

    valid_options = []
    for option in all_options:
        ds = option.openings
        if ds.issubset(open) and not strict.difference(ds):
            valid_options.append(option)

    return valid_options


def greedy_solve(grid: Grid[Cell]):
    changed = True
    while changed:
        changed = False
        for p in grid.keys():
            if grid[p].is_empty:
                options = get_options(grid, p)
                if len(options) == 1:
                    changed = True
                    grid[p] = options[0]


def get_options_lookahead(grid: Grid[Cell], colors: Grid[int], p: Vec2D, depth: int):
    all_options = get_options(grid, p)

    options_with_color = []
    for option in all_options:
        adjacent_colors = [
            colors[p + DIRECTIONS[dir]] for dir in sorted(option.openings)
        ]
        if 0 in adjacent_colors or adjacent_colors[0] != adjacent_colors[1]:
            options_with_color.append(option)

    if depth == 0:
        return options_with_color

    options_with_lookahead = []
    for option in options_with_color:
        is_viable = True
        grid[p] = option
        for neighbor in [p + DIRECTIONS[d] for d in sorted(option.openings)]:
            if colors[neighbor]:
                colors[p] = colors[neighbor]
        for dir in DIRECTIONS.values():
            neighbor = p + dir
            if neighbor not in grid:
                continue
            if grid[neighbor].is_empty:
                neighbor_options = get_options_lookahead(
                    grid, colors, neighbor, depth - 1
                )
                if not neighbor_options:
                    is_viable = False
                    break
        grid[p] = EMPTY
        colors[p] = 0
        if is_viable:
            options_with_lookahead.append(option)
    return options_with_lookahead


def lookahead_solve(grid: Grid[Cell], colors: Grid[int], depth: int = 1):
    made_progress_last_loop = True
    while made_progress_last_loop:
        made_progress_last_loop = False
        for p in grid.keys():
            if grid[p].is_empty:
                options = get_options_lookahead(grid, colors, p, depth)
                if len(options) == 1:
                    made_progress_last_loop = True
                    grid[p] = options[0]


def paint_path(grid, colors, start, color):
    for initial_dir in sorted(grid[start].openings):
        p = start
        came_from_dir = initial_dir
        while True:
            colors[p] = color
            cell = grid[p]
            direction_to_move = cell.other_direction(came_from_dir)
            delta = DIRECTIONS[direction_to_move]
            p += delta
            came_from_dir = OPPOSITE[direction_to_move]
            if grid[p].is_empty or colors[p] == color:
                break


def color_grid(grid, colors):
    for p in colors.keys():
        colors[p] = 0
    color = 1
    for p in grid.keys():
        if not grid[p].is_empty and not colors[p]:
            paint_path(grid, colors, p, color)
            color += 1


def is_solved(grid: Grid[Cell]) -> bool:
    for p in grid.keys():
        if grid[p].is_empty:
            return False
    return True


def unsolved(grid: Grid[Cell]) -> int:
    count = 0
    for p in grid.keys():
        if grid[p].is_empty:
            count += 1
    return count


def solve(grid) -> bool:
    colors = Grid.init(grid.width, grid.height, lambda _: 0)
    solved = False
    greedy_solve(grid)
    for depth in range(1, 7):
        color_grid(grid, colors)
        lookahead_solve(grid, colors, 1)
        # print(f"after quick solve, {unsolved(grid)} remain unsolved")
        solved = is_solved(grid)
        if solved:
            break

        color_grid(grid, colors)
        lookahead_solve(grid, colors, depth)
        # print(f"after depth {depth} solve, {unsolved(grid)} remain unsolved")
        solved = is_solved(grid)
        if solved:
            break
    return solved


def calculate_cost(grid):
    cost_table = {
        NS: 2,
        EW: 3,
        SE: 5,
        SW: 7,
        NE: 11,
        NW: 13,
        EMPTY: 0,
        WALL: 0,
    }
    cost = 0
    for p in grid.keys():
        cost += cost_table[grid[p]] * (1 + p.y + 1000 * p.x)
    return cost


def pretty_print(grid, colors=None):
    if colors is None:
        for line in grid.data:
            print("".join(str(x) for x in line))
    else:
        for p in grid.keys():
            if colors[p]:
                h = colors[p] / 20
                s = 0.8
                v = 0.4
                (r, g, b) = [int(x * 255) for x in colorsys.hsv_to_rgb(h, s, v)]
                print(
                    f"\033[48;2;{r};{g};{b}m{str(grid[p])}\033[0m",
                    end="",
                )
            else:
                print(str(grid[p]), end="")
            if p.x == grid.width - 1:
                print()


test_level_1 = parse("""
...#..
......
F...F.
L..7..
......
...#..
""")
greedy_solve(test_level_1)
assert calculate_cost(test_level_1) == 290521
solve(test_level_1)
assert calculate_cost(test_level_1) == 662985

test_level_2 = parse("""
F-7
|#|
L-J
""")
assert calculate_cost(test_level_2) == 50104

test_level_3 = parse("""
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
greedy_solve(test_level_3)
assert calculate_cost(test_level_3) == 1853455
solve(test_level_3)
assert calculate_cost(test_level_3) == 2663193

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            file_input = f.read()

        grid = parse(file_input)
        greedy_solve(grid)
        print("Part 1:", calculate_cost(grid))
        solved = solve(grid)
        if solved:
            print("Part 2", calculate_cost(grid))
        else:
            print("Failed to solve")
