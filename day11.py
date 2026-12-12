from typing import Self
import re
from enum import Enum
from dataclasses import dataclass


@dataclass(frozen=True)
class Range:
    low: int
    high: int

    def __lt__(self, other):
        return self.low < other.low

    def with_upper_bound(self, bound) -> Self | None:
        if bound < self.high:
            if bound < self.low:
                return None
            else:
                return Range(self.low, bound)
        return self

    def with_lower_bound(self, bound) -> Self | None:
        if bound > self.low:
            if bound > self.high:
                return None
            else:
                return Range(bound, self.high)
        return self

    def size(self) -> int:
        return self.high - self.low + 1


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
    condition: tuple[Inequality, int]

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

    def reverse(self, target: Range) -> list[Range]:
        if self.operation == Operation.PLUS:
            operator_applied = Range(
                target.low - self.operand,
                target.high - self.operand,
            )
        else:
            operator_applied = Range(
                self.operand - target.high,
                self.operand - target.low,
            )

        if not self.condition:
            return [operator_applied]

        ineq, pivot = self.condition
        if ineq == Inequality.GT:
            operator_applied = operator_applied.with_lower_bound(pivot + 1)
            no_operator = target.with_upper_bound(pivot)
        else:
            operator_applied = operator_applied.with_upper_bound(pivot - 1)
            no_operator = target.with_lower_bound(pivot)

        return [r for r in [operator_applied, no_operator] if r]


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


def compact_ranges(ranges: list[Range]) -> list[Range]:
    ranges = sorted(ranges)
    compacted = [ranges[0]]

    for i in range(1, len(ranges)):
        higher = ranges[i]
        lower = compacted[-1]
        if higher.low <= lower.high + 1:
            compacted[-1] = Range(lower.low, max(lower.high, higher.high))
        else:
            compacted.append(higher)

    return compacted


def reverse_program(program: list[Statement], target: int) -> list[Range]:
    ranges = [Range(target, target)]
    for i, stmt in reversed(list(enumerate(program))):
        prev_ranges = []
        for x in ranges:
            prev_ranges.extend(stmt.reverse(x))
        ranges = compact_ranges(prev_ranges)

    return ranges


def count_ranges(ranges: list[Range]) -> int:
    result = 0
    for r in ranges:
        result += r.size()
    return result


def inflate_ranges(ranges: list[Range]) -> list[int]:
    result = []
    for r in ranges:
        result.extend(list(range(r.low, r.high + 1)))
    return result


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

# fmt: off
test_loc_ids = [
    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
    448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
    478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507
]
# fmt: on

ranges = reverse_program(test_input, 2026)
assert inflate_ranges(ranges) == test_loc_ids
assert count_ranges(ranges) == 40

test_stmt = Statement(2, Operation.PLUS, (Inequality.GT, 5))
assert set(test_stmt.reverse(Range(1, 10))) == set([Range(1, 5), Range(6, 8)])

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            file_input = f.read()

        program = parse(file_input)
        result = eval_program(program, 2026)
        print("Part 1:", result)
        ranges = reverse_program(program, 2026)
        num_inputs = count_ranges(ranges)
        print("Part 2:", num_inputs)
