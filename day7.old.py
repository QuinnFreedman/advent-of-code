from typing import Iterable
import re


class Absolute:
    def __init__(self, name: str, x: int, y: int):
        self.name = name
        self.position = (x, y)

    def __str__(self):
        return f"[{self.name} @ {self.position}]"

    def compute(self, graph):
        return self.position

    def dependencies(self):
        return []

    def inversions(self):
        return []

    def location_signature(self):
        return ("@", *self.position)


class Relative:
    def __init__(self, name: str, dx: int, dy: int, other: str):
        self.name = name
        self.delta = (dx, dy)
        self.other = other

    def __str__(self):
        return f"[{self.name} @ {self.other} + {self.delta}]"

    def compute(self, values):
        other_pos = values[self.other]
        return (other_pos[0] + self.delta[0], other_pos[1] + self.delta[1])

    def dependencies(self):
        return [self.other]

    def inversions(self):
        return [Relative(self.other, -self.delta[0], -self.delta[1], self.name)]

    def location_signature(self):
        return ("~", *self.delta, self.other)


class Between:
    def __init__(self, name: str, a: str, b: str):
        self.name = name
        self.a = a
        self.b = b

    def __str__(self):
        return f"[{self.a} > {self.name} < {self.b}]"

    def compute(self, values):
        a = values[self.a]
        b = values[self.b]
        return ((a[0] + b[0]) // 2, (a[1] + b[1]) // 2)

    def dependencies(self):
        return [self.a, self.b]

    def inversions(self):
        return [
            Extrapolate(self.a, self.b, self.name),
            Extrapolate(self.b, self.a, self.name),
        ]

    def location_signature(self):
        return ("><", *sorted((self.a, self.b)))


class Extrapolate:
    def __init__(self, name: str, other: str, center: str):
        self.name = name
        self.other = other
        self.center = center

    def __str__(self):
        return f"[{self.name} <- {self.center} <- {self.other}]"

    def compute(self, values):
        a = values[self.other]
        b = values[self.center]
        return (b[0] + (b[0] - a[0]), b[1] + (b[1] - a[1]))

    def dependencies(self):
        return [self.other, self.center]

    def location_signature(self):
        return ("<-", self.center, self.other)


class Equal:
    def __init__(self, name: str, other: str):
        self.name = name
        self.other = other

    def __str__(self):
        return f"[{self.name} @ {self.other}]"

    def compute(self, values):
        return values[self.other]

    def dependencies(self):
        return [self.other]

    def location_signature(self):
        return ("=", self.other)


def parse_input(input_str: str):
    absolute_pattern = re.compile(r"([A-Z]+) is at (\d+),(\d+)")
    relative_pattern = re.compile(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)")
    between_pattern = re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)")

    instructions = []
    for line in input_str.splitlines():
        match = absolute_pattern.fullmatch(line)
        if match:
            name, x, y = match.groups()
            instructions.append(Absolute(name, int(x), int(y)))
            continue
        match = relative_pattern.fullmatch(line)
        if match:
            name, x, y, other = match.groups()
            instructions.append(Relative(name, int(x), int(y), other))
            continue
        match = between_pattern.fullmatch(line)
        if match:
            name, a, b = match.groups()
            instructions.append(Between(name, a, b))
            continue

        print("No match for line:", line)
        return None

    return instructions


def build_graph(instructions):
    graph = {}
    for fact in instructions:
        graph.setdefault(fact.name, []).append(fact)
        for new in fact.inversions():
            graph.setdefault(new.name, []).append(new)

    equalities = {}
    for location, facts in graph.items():
        for fact in facts:
            equalities.setdefault(fact.location_signature(), []).append(location)

    for names in equalities.values():
        for a, b in pairwise(names):
            graph.setdefault(a, []).append(Equal(a, b))
            graph.setdefault(b, []).append(Equal(b, a))

    return graph


def solve_graph(graph):
    known = {}
    last_known = -1
    while len(known) > last_known:
        last_known = len(known)
        for location, facts in graph.items():
            if location in known:
                continue
            for fact in facts:
                if all(key in known for key in fact.dependencies()):
                    deps = dict((key, known[key]) for key in fact.dependencies())
                    known[location] = fact.compute(deps)
                    print(f"{location} is at {known[location]}")
                    continue
    return known


test_input = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

test_instructions = parse_input(test_input)
for fact in test_instructions:
    print(str(fact))

print("---")

test_graph = build_graph(test_instructions)
for facts in test_graph.values():
    for fact in facts:
        print(str(fact))

print("---")

test_solution = solve_graph(test_graph)

assert test_solution["SHOVEL"] == (10185, 13797)

print("\n\n")

test_input_2 = """A is at 0,0
A is -5,-5 from B
B is between A and C
C is between X and Y
SHOVEL is between Y and X
"""

test_instructions_2 = parse_input(test_input_2)
for fact in test_instructions_2:
    print(str(fact))

print("---")

test_graph_2 = build_graph(test_instructions_2)
for facts in test_graph_2.values():
    for fact in facts:
        print(str(fact))

print("---")

test_solution_2 = solve_graph(test_graph_2)

print("\n\n")

test_input_3 = """A is at 0,0
D is at 2,0
A is between B and C
D is between B and X
C is between D and X
"""
test_instructions_3 = parse_input(test_input_3)
for fact in test_instructions_3:
    print(str(fact))

print("---")

test_graph_3 = build_graph(test_instructions_3)
for facts in test_graph_3.values():
    for fact in facts:
        print(str(fact))

print("---")

test_solution_3 = solve_graph(test_graph_3)

# if __name__ == "__main__":
#     import sys

#     with open(sys.argv[1]) as f:
#         input = f.read()

#     instructions = parse_input(input)
#     graph = build_graph(instructions)
#     solution = solve_graph(graph)
#     print("SHOVEL:", solution["SHOVEL"])
#     print("X:", solution["X"])
