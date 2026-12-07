from math import sqrt


def parse_graph(input_str: str) -> dict[int, set[int]]:
    graph = {}
    for line in input_str.split():
        [n, rest] = line.split("-")
        n = int(n)
        connected_to = [int(x) for x in rest.split(",")]
        for other in connected_to:
            graph.setdefault(n, set()).add(other)
            graph.setdefault(other, set()).add(n)
    return graph


def search_graph(
    graph: dict[int, set[int]],
    degree: int | None,
    neighbors: list[int],
    exclude: set[int],
):
    for v, e in graph.items():
        if v in exclude:
            continue

        if len(e) != degree:
            continue

        if not neighbors.issubset(e):
            continue

        return v


def build_grid(graph: dict[int, set[int]]):
    used = set()
    grid_size = int(sqrt(len(graph)))
    assert grid_size**2 == len(graph)
    grid = [[None for _ in range(grid_size)] for _ in range(grid_size)]
    for y in range(grid_size):
        for x in range(grid_size):
            degree = 4
            if y == 0 or y == grid_size - 1:
                degree -= 1
            if x == 0 or x == grid_size - 1:
                degree -= 1

            neighbors = set()
            if y > 0:
                neighbors.add(grid[y - 1][x])
            if x > 0:
                neighbors.add(grid[y][x - 1])

            n = search_graph(graph, degree, neighbors, used)
            if n is None:
                raise f"Error: no match at y:{y}, x:{x}"
            grid[y][x] = n
            used.add(n)
    return grid


assert build_grid(parse_graph("7-8 6-9,8 1-4,6 5-7,6,2 9-2,4 3-1 8-3"))[1][1] == 6


def get_orientation(grid):
    coords = [None] * 4
    for y in range(len(grid)):
        for x in range(len(grid)):
            if grid[y][x] == 1:
                coords[0] = (y, x)
            elif grid[y][x] == 2:
                coords[1] = (y, x)
            elif grid[y][x] == 3:
                coords[2] = (y, x)
            elif grid[y][x] == 2026:
                coords[3] = (y, x)

    target_coords = [(30, 47), (59, 29), (35, 56)]

    for i in range(8):
        # rotate
        for p in range(len(coords)):
            coords[p] = (coords[p][1], -coords[p][0])

        # translate
        dy = target_coords[0][0] - coords[0][0]
        dx = target_coords[0][1] - coords[0][1]
        for p in range(len(coords)):
            coords[p] = (coords[p][0] + dy, coords[p][1] + dx)

        if coords[:3] == target_coords:
            return coords[3]

        # flip
        if i == 3:
            for p in range(len(coords)):
                coords[p] = (coords[p][1], coords[p][0])


if __name__ == "__main__":
    import sys

    with open(sys.argv[1]) as f:
        input = f.read()
    graph = parse_graph(input)
    grid = build_grid(graph)
    center_idx = len(grid) // 2
    print("center:", grid[center_idx][center_idx])
    (y, x) = get_orientation(grid)
    print(f"2026: ({x},{y})")
