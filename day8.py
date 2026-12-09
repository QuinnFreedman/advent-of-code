import re
import math


def parse(input: str):
    match = re.fullmatch(
        r"Seed: ([a-z]+)\s+Password start: (\d+)\s+Password length: (\d+)\s*", input
    )
    if not match:
        print("Parsing error")
        return None

    seed, start, length = match.groups()
    return (seed, int(start), int(length))


def expand(seed: str, target_len: int):
    string = seed
    i = 0
    while len(string) < target_len:
        string += string[i : 2 * i + 1][::-1]
        i += 1
    return string


def generate_password(seed, start, length):
    string = expand(seed, start + length - 1)
    return string[start - 1 : start - 1 + length]


def iterative_backwards_get_character(seed, index):
    while index >= len(seed):
        num_iterations = int(
            math.floor(0.5 * math.sqrt(8 * (index - len(seed)) + 1) - 0.5) + 1
        )
        string_length = len(seed) + num_iterations * (num_iterations + 1) // 2
        index = (string_length - index) + num_iterations - 2
    return seed[index]


def backwards_generate_password(seed, start, length):
    password = ""
    for i in range(length):
        password += iterative_backwards_get_character(seed, start - 1 + i)
    return password


ONE_TRILLION = 100000000000000

test_input = "Seed: abcde Password start: 60 Password length: 8"
test_seed, test_start, test_length = parse(test_input)
assert generate_password(test_seed, test_start, test_length) == "dceacbed"
assert backwards_generate_password(test_seed, test_start, test_length) == "dceacbed"
assert (
    backwards_generate_password(test_seed, test_start + ONE_TRILLION, test_length)
    == "edebcaac"
)


if __name__ == "__main__":
    import sys

    with open(sys.argv[1]) as f:
        input = f.read()

    seed, start, length = parse(input)

    print("Part 1:", backwards_generate_password(seed, start, length))
    print("Part 2:", backwards_generate_password(seed, start + ONE_TRILLION, length))
