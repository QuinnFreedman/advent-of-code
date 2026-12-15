from typing import Sequence
import re
import numpy as np


def parse_input(input_str: str):
    absolute_pattern = re.compile(r"([A-Z]+) is at (\d+),(\d+)")
    relative_pattern = re.compile(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)")
    between_pattern = re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)")

    equations = []
    variables = set()
    for line in input_str.splitlines():
        match = absolute_pattern.fullmatch(line)
        if match:
            name, x, y = match.groups()
            equations.append(({name: 1}, (int(x), int(y))))
            variables.add(name)
            continue
        match = relative_pattern.fullmatch(line)
        if match:
            name, x, y, other = match.groups()
            equations.append(({name: 1, other: -1}, (int(x), int(y))))
            variables.add(name)
            variables.add(other)
            continue
        match = between_pattern.fullmatch(line)
        if match:
            name, a, b = match.groups()
            equations.append(({name: -1, a: 0.5, b: 0.5}, (0, 0)))
            variables.add(name)
            variables.add(a)
            variables.add(b)
            continue

        print("No match for line:", line)
        return None

    return equations, variables


def solve_system(
    variables: set[str], equations: list[tuple[dict[str, int | float], Sequence[int]]]
) -> dict[str, Sequence[int]]:
    order = list(variables)
    indices = dict((v, i) for i, v in enumerate(order))

    A = np.zeros((len(equations), len(variables)), dtype=np.float32)
    y = np.zeros((len(equations), 2), dtype=np.float32)
    for i, (coeffs, ys) in enumerate(equations):
        for var, coeff in coeffs.items():
            A[i][indices[var]] = coeff
        y[i] = ys

    x = np.linalg.lstsq(A, y, rcond=None)[0]

    return {name: tuple(int(round(n)) for n in x[i]) for i, name in enumerate(indices)}


def solve(input_str: str) -> dict[str, Sequence[int]]:
    equations, variables = parse_input(input_str)
    return solve_system(variables, equations)


test_input = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

assert solve(test_input)["SHOVEL"] == (10185, 13797)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            input = f.read()

        solution = solve(input)
        print("SHOVEL:", solution["SHOVEL"])
        print("X:", solution["X"])
