from collections import deque
import re


class Append:
    def __init__(self, n: int):
        self.n = n

    def apply(self, input: int):
        return input * 10 + self.n

    def __str__(self):
        return f"[{self.n}]"


class Multiply:
    def __init__(self, n: int):
        self.n = n

    def apply(self, input: int):
        return input * self.n

    def __str__(self):
        return f"[*{self.n}]"


class Divide:
    def __init__(self, n: int):
        self.n = n

    def apply(self, input: int):
        return input // self.n

    def __str__(self):
        return f"[/{self.n}]"


class Substitute:
    def __init__(self, a: int, b: int):
        self.a = a
        self.b = b

    def apply(self, input: int):
        input_str = str(input)
        replaced = input_str.replace(str(self.a), str(self.b))
        return int(replaced)

    def __str__(self):
        return f"[{self.a}->{self.b}]"


class Oct:
    def apply(self, input: int):
        return int(oct(input)[2:])

    def __str__(self):
        return "[oct]"


class Bksp:
    def apply(self, input: int):
        trimmed = str(input)[:-1]
        if trimmed:
            return int(trimmed)
        return 0

    def __str__(self):
        return "[bksp]"


assert Append(3).apply(0) == 3
assert Append(3).apply(3) == 33
assert Divide(7).apply(118) == 16
assert Divide(7).apply(16) == 2
assert Substitute(1, 8).apply(101) == 808
assert Substitute(0, 8).apply(0) == 8
assert Oct().apply(123) == 173
assert Oct().apply(173) == 255
assert Bksp().apply(26) == 2
assert Bksp().apply(2) == 0


def parse_buttons(input: str):
    buttons = []
    strings = re.findall(r"\[([^\s]*)\]", input)

    expressions = [
        (re.compile(r"(\d)"), Append),
        (re.compile(r"\*(\d)"), Multiply),
        (re.compile(r"/(\d)"), Divide),
        (re.compile(r"(\d)->(\d)"), Substitute),
        (re.compile(r"oct"), Oct),
        (re.compile(r"bksp"), Bksp),
    ]

    def parse_expr(string: str):
        for expr, func in expressions:
            match = expr.fullmatch(string)
            if match:
                return func(*(int(x) for x in match.groups()))

    for string in strings:
        match = parse_expr(string)
        if match:
            buttons.append(match)
            continue
        return None

    return buttons


def get_all_numbers(input_str: str, max_buttons: int | None) -> set[int]:
    buttons = parse_buttons(input_str)
    stack = []
    stack.append((0, []))
    seen_numbers = {0: []}
    while len(stack) != 0:
        number, sequence = stack.pop()
        for button in buttons:
            result = button.apply(number)
            if result > 9999:
                continue
            new_seq = [*sequence, button]
            if result in seen_numbers and len(seen_numbers[result]) < len(new_seq):
                continue
            seen_numbers[result] = new_seq
            if max_buttons is None or len(new_seq) < max_buttons:
                stack.append((result, new_seq))

    return set(seen_numbers.keys())


assert (
    len(
        get_all_numbers("[9] [*9] [/2] [1->9] [oct] [bksp]", 3).symmetric_difference(
            {
                0,
                1,
                2,
                4,
                5,
                8,
                9,
                11,
                13,
                36,
                40,
                49,
                81,
                89,
                99,
                119,
                121,
                143,
                729,
                819,
                891,
                999,
            }
        )
    )
    == 0
)


if __name__ == "__main__":
    import sys

    with open(sys.argv[1]) as f:
        input = f.read().rstrip()

    print("values reachable with three keys", sum(get_all_numbers(input, 3)))
    print("values reachable with unlimited", sum(get_all_numbers(input, None)))
