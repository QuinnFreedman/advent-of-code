from typing import List


def make_grid(input: str):
    grid = []
    for row in input.split():
        grid.append([c == "#" for c in row])

    return grid


def get_corner_points(y, x, size):
    return [(y, x), (y + size, x), (y + size, x + size), (y, x + size)]


def get_corner_points_rotated(y, x, size):
    squares = [get_corner_points(y, x, size)]
    for i in range(1, size):
        last = squares[-1]
        squares.append(
            [
                (last[0][0], last[0][1] + 1),
                (last[1][0] - 1, last[1][1]),
                (last[2][0], last[2][1] - 1),
                (last[3][0] + 1, last[3][1]),
            ]
        )
    return squares


def count_squares(grid: List[List[str]], with_rotations: bool = False):
    count = 0
    grid_height = len(grid)
    grid_width = len(grid[0])
    for y in range(0, grid_height - 1):
        for x in range(0, grid_width - 1):
            # print(f"y: {y}, x: {x}")
            if grid[y][x] or with_rotations:
                for size in range(1, min(grid_width - x, grid_height - y)):
                    # print(f"  size: {size}")
                    if with_rotations:
                        squares = get_corner_points_rotated(y, x, size)
                    else:
                        squares = [get_corner_points(y, x, size)]
                    for square in squares:
                        # print(f"    square: {square}")
                        if all(grid[i][j] for (i, j) in square):
                            # print(f"      +1")
                            count += 1
    return count


one_square = [
    "#...# ..... ..... ..... #...#",
    ".#..# ..... ..... .#..# .....",
    "..... ..... .##.. .##.. .....",
    "#.### .##.# ##.## .#.#. .##.#",
]

two_squares = [
    "#..# .##. .##. #..#",
    "#...# ..... ..#.# ..... #.#.#",
    "#...#.. ....... ..#...# ....... #...#.. ....... ..#...#",
    ".##.. .##.# ..... #.##. ..##.",
]

five_squares = "#.#.# ..... #.#.# ..... #.#.#"

thirty_squares = "##### " * 5

for map in one_square:
    assert count_squares(make_grid(map)) == 1

for map in two_squares:
    assert count_squares(make_grid(map)) == 2

assert count_squares(make_grid(five_squares)) == 5
assert count_squares(make_grid(thirty_squares)) == 30

one_square_rotated = [
    "#...# ..... ..... ..... #...#",
    ".#... ....# ..... #.... ...#.",
    "..#.. ..... #...# ..... ..#..",
    "....#.. ....... #...... ....... ......# ....... ..#....",
]

six_squares_rotated = [
    "#..#..# ....... ....... #..#..# ....... ....... #..#..#",
    "..#.... ....#.. .#....# ...#... #....#. ..#.... ....#..",
]

five_squares_rotated = "#.### .##.# ##.## .#.#. .##.#"

full_7x7 = "####### " * 7

for map in one_square_rotated:
    assert count_squares(make_grid(map), True) == 1

for map in six_squares_rotated:
    assert count_squares(make_grid(map), True) == 6

assert count_squares(make_grid(five_squares_rotated), True) == 5
assert count_squares(make_grid(full_7x7), True) == 196

if __name__ == "__main__":
    import sys

    with open(sys.argv[1]) as f:
        string = f.read()
    print("square count (ignoring rotations):", count_squares(make_grid(string)))
    print("square count (with rotations):", count_squares(make_grid(string), True))
