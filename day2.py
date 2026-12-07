import sys
from collections import Counter

with open(sys.argv[1]) as f:
    program = f.read().rstrip()


def calculate_distance(program):
    checkpoints = "roygbv"
    position = 0
    distance_traveled = 0

    def step():
        nonlocal position, distance_traveled
        position += 1
        distance_traveled += 1
        if position == len(checkpoints):
            position = 0

    for instruction in program:
        step()
        while checkpoints[position] != instruction:
            step()

    return distance_traveled


def maximize_distance(program):
    counter = Counter(program)
    new_prog = ""
    current = "r"

    def get_farthest_letter():
        nonlocal current
        pattern = "roygbv"
        test = pattern.find(current)
        while True:
            if counter[pattern[test]]:
                return pattern[test]
            test -= 1
            if test < 0:
                test = len(pattern) - 1

    while counter.total() != 0:
        farthest = get_farthest_letter()
        new_prog += farthest * counter[farthest]
        counter[farthest] = 0

    return new_prog


assert maximize_distance("rybryb") == "rrbbyy"
assert maximize_distance("vrvbvg") == "rvvvbg"
assert calculate_distance(maximize_distance("groovyyoyo")) == 55
assert calculate_distance(maximize_distance("roygbvroygbvroygbv")) == 103

print("before rewrite, traveled:", calculate_distance(program))
print("after rewrite, traveled:", calculate_distance(maximize_distance(program)))
