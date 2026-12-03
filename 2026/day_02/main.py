from tail_recursive import tail_recursive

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


result = 0
current_point = "r"
for command in program:
    steps = calc_steps(current_point, command)
    result += steps
    current_point = command

print(f"1st part {result=}")


@tail_recursive
def eval_rest_of_string(
    current_char: str,
    string: str,
    acc: int = 0,
) -> int:
    if string == "":
        return acc

    uniq = "".join(dict.fromkeys(string))
    char2step = {char: calc_steps(current_char, char) for char in uniq}
    term, best_char = max((num, char) for char, num in char2step.items())

    return eval_rest_of_string.tail_call(
        best_char,
        string.replace(best_char, "", count=1),
        acc + term,
    )


print(eval_rest_of_string("r", program))
