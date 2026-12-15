import math
from heapq import heappop, heappush
from grid_utils import *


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
            if neighbor not in grid or grid[neighbor]:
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
