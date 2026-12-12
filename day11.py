from typing import Callable
import re
from enum import Enum
from dataclasses import dataclass


def PLUS(acc, x):
    return acc + x


def MINUS(acc, x):
    return x - acc


def GT(acc, x):
    return acc > x


def LT(acc, x):
    return acc < x


def pprint_func(func):
    if func == PLUS:
        return "+"
    if func == MINUS:
        return "+"
    if func == GT:
        return ">"
    if func == LT:
        return "<"
    return str(func)


@dataclass(frozen=True)
class Statement:
    operand: int
    operation: Callable[[int, int], int]
    condition: (Callable[[int, int], bool], int)

    def compute(self, acc: int) -> int:
        if self.condition:
            (predicate, value) = self.condition
            if not predicate(acc, value):
                return acc

        return self.operation(acc, self.operand)

    def __str__(self):
        string = f"{self.operand} {pprint_func(self.operation)} x"
        if self.condition:
            string += f" if x {pprint_func(self.condition[0])} {self.condition[1]}"
        return string


def parse(input_text: str) -> list[Statement]:
    add = re.compile(r"acc = acc \+ (-?\d+)")
    sub = re.compile(r"acc = (-?\d+) - acc")
    cond_add = re.compile(r"acc = acc \+ (-?\d+) if acc ([<>]) (-?\d+)")
    cond_sub = re.compile(r"acc = (-?\d+) - acc if acc ([<>]) (-?\d+)")

    program = []
    for line in input_text.splitlines():
        if not line:
            continue

        match = add.fullmatch(line)
        if match:
            [num] = match.groups()
            program.append(Statement(int(num), PLUS, None))
            continue
        match = sub.fullmatch(line)
        if match:
            [num] = match.groups()
            program.append(Statement(int(num), MINUS, None))
            continue
        match = cond_add.fullmatch(line)
        if match:
            [num, symbol, other] = match.groups()
            pred = GT if symbol == ">" else LT
            program.append(Statement(int(num), PLUS, (pred, int(other))))
            continue
        match = cond_sub.fullmatch(line)
        if match:
            [num, symbol, other] = match.groups()
            pred = GT if symbol == ">" else LT
            program.append(Statement(int(num), MINUS, (pred, int(other))))
            continue

        raise Exception(f'Failed to match line "{line}"')

    return program


def eval_program(program: list[Statement], start: int) -> int:
    acc = start
    for stmt in program:
        acc = stmt.compute(acc)
    return acc


test_input = parse("""
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
""")
assert eval_program(test_input, 2026) == 3545

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            file_input = f.read()

        program = parse(file_input)
        result = eval_program(program, 2026)
        print("Part 1:", result)
