with open("input") as inp:
    program = inp.read().strip()

pattern = "roygbv"


def calc_steps(current_point: str, command: str) -> int:
    if current_point == command:
        return 6
    else:
        curr_idx = pattern.index(current_point)
        com_idx = pattern.index(command)
        if curr_idx < com_idx:
            return com_idx - curr_idx
        else:
            return 6 - abs(curr_idx - com_idx)


def eval_rest_of_string(current_char: str, string: str) -> tuple[str, str]:
    uniq = "".join(dict.fromkeys(string))
    char2step = {char: calc_steps(current_char, char) for char in uniq}
    best_char = max((num, char) for char, num in char2step.items())[1]
    return best_char, string.replace(best_char, "", count=1)


result = 0
current_point = "r"
for command in program:
    steps = calc_steps(current_point, command)
    # print(current_point, command, steps)
    result += steps
    current_point = command

print(f"1st part {result=}")


result = 0
current_point = "r"
new_program = [char for char in program]
rest = program
for i, command in enumerate(program):
    if rest == "":
        break
    best_char, rest = eval_rest_of_string(current_point, rest)
    new_program[i] = best_char
    current_point = best_char
print("".join(new_program))
current_point = "r"
for command in new_program:
    steps = calc_steps(current_point, command)
    # print(current_point, command, steps)
    result += steps
    current_point = command
print(f"2nd part {result=}")
