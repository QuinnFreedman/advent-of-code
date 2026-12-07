def minimal_print_instructions(barcode: str):
    for i in range(1, len(barcode) + 1):
        solution = try_instruction_count(barcode, i)
        if solution:
            return solution.replace("?", "r")


def try_instruction_count(barcode: str, count: int) -> str | None:
    instructions = ["?"] * count
    for i in range(len(barcode)):
        c = barcode[i]
        if c == "?":
            continue

        instr_ptr = i % count
        if instructions[instr_ptr] == c:
            pass
        elif instructions[instr_ptr] == "?":
            instructions[instr_ptr] = c
        else:
            return None
    return "".join(instructions)


assert len(minimal_print_instructions("o??v???y")) == 5
assert len(minimal_print_instructions("??bg?v??")) == 4
assert len(minimal_print_instructions("??b?????")) == 1

# print(minimal_print_instructions("r?vb??og"))

if __name__ == "__main__":
    import sys

    with open(sys.argv[1]) as f:
        input = f.read()

    total = sum(len(minimal_print_instructions(x)) for x in input.split())
    print("Line by line:", total)

    print("All together:", len(minimal_print_instructions(input.replace("\n", ""))))
