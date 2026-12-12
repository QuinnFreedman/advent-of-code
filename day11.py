from typing import Callable
import re
from enum import Enum
from dataclasses import dataclass


class Operation(Enum):
    PLUS = 0
    MINUS = 1

    def __str__(self):
        symbols = {Operation.PLUS: "+", Operation.MINUS: "-"}
        return symbols[self]


class Inequality(Enum):
    GT = 0
    LT = 1

    def __str__(self):
        symbols = {Inequality.GT: ">", Inequality.LT: "<"}
        return symbols[self]


@dataclass(frozen=True)
class Statement:
    operand: int
    operation: Operation
    condition: (Inequality, int)

    def compute(self, acc: int) -> int:
        if self.condition:
            (ineq, value) = self.condition
            condition_met = (ineq == Inequality.GT and acc > value) or (
                ineq == Inequality.LT and acc < value
            )
            if not condition_met:
                return acc

        if self.operation == Operation.PLUS:
            return acc + self.operand
        else:
            return self.operand - acc

    def __str__(self):
        string = f"{self.operand} {str(self.operation)} x"
        if self.condition:
            string += f" if x {str(self.condition[0])} {self.condition[1]}"
        return string

    def _reverse_operation(self, target: int) -> int:
        if self.operation == Operation.PLUS:
            return target - self.operand
        else:
            return self.operand - target

    def reverse(self, target: int) -> list[int]:
        candidates = [self._reverse_operation(target)]
        if self.condition:
            candidates.append(target)
        return [c for c in candidates if self.compute(c) == target]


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
            program.append(Statement(int(num), Operation.PLUS, None))
            continue
        match = sub.fullmatch(line)
        if match:
            [num] = match.groups()
            program.append(Statement(int(num), Operation.MINUS, None))
            continue
        match = cond_add.fullmatch(line)
        if match:
            [num, symbol, other] = match.groups()
            pred = Inequality.GT if symbol == ">" else Inequality.LT
            program.append(Statement(int(num), Operation.PLUS, (pred, int(other))))
            continue
        match = cond_sub.fullmatch(line)
        if match:
            [num, symbol, other] = match.groups()
            pred = Inequality.GT if symbol == ">" else Inequality.LT
            program.append(Statement(int(num), Operation.MINUS, (pred, int(other))))
            continue

        raise Exception(f'Failed to match line "{line}"')

    return program


def eval_program(program: list[Statement], start: int) -> int:
    acc = start
    for stmt in program:
        acc = stmt.compute(acc)
    return acc


def reverse_program(program: list[Statement], target: int) -> int:
    possibilities = [target]
    for i, stmt in reversed(list(enumerate(program))):
        prev_possibilities = []
        for x in possibilities:
            prev_possibilities.extend(stmt.reverse(x))
        possibilities = sorted(set(prev_possibilities))
        print(f"after line {i}, {len(possibilities)} possibilities")

    return possibilities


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
assert len(reverse_program(test_input, 2026)) == 40

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            file_input = f.read()

        program = parse(file_input)
        result = eval_program(program, 2026)
        print("Part 1:", result)
        inputs = len(reverse_program(program, 2026))
        print("Part 2:", inputs)
