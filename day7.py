from typing import Iterable
import re


class Absolute:
    def __init__(self, name: str, x: int, y: int):
        self.name = name
        self.position = (x, y)

    def __str__(self):
        return f"[{self.name} @ {self.position}]"

    def solve(self, graph):
        return self.position


class Relative:
    def __init__(self, name: str, dx: int, dy: int, other: str):
        self.name = name
        self.delta = (dx, dy)
        self.other = other
        self.position = None

    def __str__(self):
        return f"[{self.name} @ {self.other} + {self.delta}]"

    def solve(self, graph):
        if self.position is None:
            other_pos = graph[self.other].solve(graph)
            self.position = (other_pos[0] + self.delta[0], other_pos[1] + self.delta[1])
        return self.position


class Between:
    def __init__(self, name: str, a: str, b: str):
        self.name = name
        self.a = a
        self.b = b
        self.position = None

    def __str__(self):
        return f"[{self.a} <> {self.name} <> {self.b}]"

    def solve(self, graph):
        if self.position is None:
            a = graph[self.a].solve(graph)
            b = graph[self.b].solve(graph)
            self.position = ((a[0] + b[0]) // 2, (a[1] + b[1]) // 2)

        return self.position


def parse_numbers(inputs: Iterable[str]):
    result = []
    for x in inputs:
        if x.startswith("+"):
            result.append(int(x[1:]))
        else:
            try:
                parsed = int(x)
            except:
                parsed = x
            result.append(parsed)
    return result


def parse_input(input_str: str):
    patterns = [
        (re.compile(r"([A-Z]+) is at (\d+),(\d+)"), Absolute),
        (re.compile(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)"), Relative),
        (re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)"), Between),
    ]
    instructions = []
    for line in input_str.splitlines():
        matched = False
        for regex, func in patterns:
            match = regex.fullmatch(line)
            if match:
                instructions.append(func(*parse_numbers(match.groups())))
                matched = True
                break
        if not matched:
            print("No match for line:", line)
            return None

    result = {}
    for i in instructions:
        result[i.name] = i
    return result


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
assert test_instructions["SHOVEL"].solve(test_instructions) == (10185, 13797)

if __name__ == "__main__":
    import sys

    with open(sys.argv[1]) as f:
        input = f.read()

    instructions = parse_input(input)
    print("SHOVEL:", instructions["SHOVEL"].solve(instructions))
    print("X:", instructions["X"].solve(instructions))
