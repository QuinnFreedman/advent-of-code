from grid_utils import Grid, Vec2D


def make_grid(input: str) -> Grid[bool]:
    data = []
    for row in input.split():
        data.append([c == "#" for c in row])

    return Grid(data)


def count_squares(grid: Grid[bool]):
    count = 0
    for p in grid.iter_range(0, 0, grid.width - 1, grid.height - 1):
        if grid[p]:
            for size in range(1, min(grid.width - p.x, grid.height - p.y)):
                corners = [
                    Vec2D(0, 0),
                    Vec2D(size, 0),
                    Vec2D(size, size),
                    Vec2D(0, size),
                ]
                if all(grid[p + corner] for corner in corners):
                    count += 1
    return count


def count_squares_with_rotations(grid: Grid[bool]):
    count = 0
    for p in grid.iter_range(0, 0, grid.width - 1, grid.height - 1):
        if grid[p]:
            for p2 in grid.iter_range(p.x + 1, p.y, grid.width, grid.height):
                delta = p2 - p
                corners = [
                    p,
                    p2,
                    Vec2D(p2.x - delta.y, p2.y + delta.x),
                    Vec2D(p.x - delta.y, p.y + delta.x),
                ]
                if all(c in grid and grid[c] for c in corners):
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
    assert count_squares_with_rotations(make_grid(map)) == 1

for map in six_squares_rotated:
    assert count_squares_with_rotations(make_grid(map)) == 6

assert count_squares_with_rotations(make_grid(five_squares_rotated)) == 5
assert count_squares_with_rotations(make_grid(full_7x7)) == 196

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            string = f.read()
        print("square count (ignoring rotations):", count_squares(make_grid(string)))
        print(
            "square count (with rotations):",
            count_squares_with_rotations(make_grid(string)),
        )
