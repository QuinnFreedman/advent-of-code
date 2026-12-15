from enum import Enum
from dataclasses import dataclass


@dataclass(frozen=True)
class Vec2D:
    x: int
    y: int

    def __add__(self, other):
        return Vec2D(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vec2D(self.x - other.x, self.y - other.y)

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

    def iter_range(self, xmin, ymin, xmax, ymax):
        ymin = max(ymin, 0)
        ymax = min(ymax, self.height)
        xmin = max(xmin, 0)
        xmax = min(xmax, self.width)
        for y in range(ymin, ymax):
            for x in range(xmin, xmax):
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


N = Direction.N
E = Direction.E
S = Direction.S
W = Direction.W

PRETTY_PRINT_DIR_LOOKUP = {
    N: "↑",
    S: "↓",
    E: "→",
    W: "←",
}

DIRECTIONS: dict[Direction, Vec2D] = {
    N: Vec2D(0, -1),
    S: Vec2D(0, 1),
    E: Vec2D(1, 0),
    W: Vec2D(-1, 0),
}
OPPOSITE: dict[Direction, Direction] = {N: S, S: N, E: W, W: E}
