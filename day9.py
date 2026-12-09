from enum import Enum


N = 1
E = 2
S = 3
W = 4


def parse(string):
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

    return [[lookup[c] for c in s] for s in string.splitlines() if s]


def get_options(board, x, y):
    directions = {N: (0, -1), S: (0, 1), E: (1, 0), W: (-1, 0)}
    opposite = {N: S, S: N, E: W, W: E}

    strict = set()
    open = set()

    for direction, (dx, dy) in directions.items():
        _x = x + dx
        _y = y + dy
        if _x < 0 or _x >= len(board[0]) or _y < 0 or _y >= len(board):
            continue
        if board[_y][_x] is None:
            open.add(direction)
        elif opposite[direction] in board[_y][_x]:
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


def greedy_solve(grid):
    has_updated = True
    while has_updated:
        has_updated = False
        for y in range(len(grid)):
            for x in range(len(grid[0])):
                if grid[y][x] == None:
                    options = get_options(grid, x, y)
                    if len(options) == 1:
                        has_updated = True
                        grid[y][x] = options[0]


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
    for y in range(len(grid)):
        for x in range(len(grid[0])):
            cost += cost_table[grid[y][x]] * (1 + y + 1000 * x)
    return cost


def pretty_print(grid):
    lookup = {
        (N, S): "│",
        (E, W): "─",
        (N, W): "┘",
        (N, E): "└",
        (S, W): "┐",
        (S, E): "┌",
        (): "▒",
        None: "･",
    }
    for line in grid:
        print("".join(lookup[x] for x in line))


test_board = parse("""
...#..
......
F...F.
L..7..
......
...#..
""")

pretty_print(test_board)
print()
greedy_solve(test_board)
pretty_print(test_board)

micro_test = parse("""
F-7
|#|
L-J
""")

assert calculate_cost(micro_test) == 50104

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

if __name__ == "__main__":
    import sys

    with open(sys.argv[1]) as f:
        input = f.read()

    grid = parse(input)
    greedy_solve(grid)
    print(calculate_cost(grid))
