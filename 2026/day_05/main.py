import re
import sys
from pathlib import Path


def read_available_buttons(string: str) -> set[str]:
    return set(re.findall(r"\[.*?\]", string))


# input = Path("input_example").read_text().strip()
input = Path("input").read_text().strip()
buttons = read_available_buttons(input)
print(f"Our buttons: {buttons}")


def apply_op(op: str, num: int) -> int:
    result = num
    if op == "[oct]":
        result = int(f"{num:o}")
    if op == "[bksp]":
        if len(str(num)) == 1:
            result = 0
        else:
            result = int(str(num)[:-1])
    replace_match = re.fullmatch(r"\[(\d+)->(\d+)\]", op)
    if replace_match:
        result = int(str(num).replace(replace_match.group(1), replace_match.group(2)))
    divide_match = re.fullmatch(r"\[/(\d+)\]", op)
    if divide_match:
        result = num // int(divide_match.group(1))
    multiply_match = re.fullmatch(r"\[\*(\d+)\]", op)
    if multiply_match:
        result = num * int(multiply_match.group(1))
    number_match = re.fullmatch(r"\[(\d+)\]", op)
    if number_match:
        if num == 0:
            result = int(number_match.group(1))
        else:
            result = int(str(num) + number_match.group(1))
    if len(str(result)) > 4:
        return num
    else:
        return result


result_set = {0}
start = 0
first_operations = {b for b in buttons if re.fullmatch(r"\[\d+\]|\[0->\d+\]", b)}
for first_op in first_operations:
    first_num = apply_op(first_op, start)
    result_set.add(first_num)
    for second_op in buttons:
        if second_op == "[bksp]" and len(str(first_num)) < 2:
            continue
        second_num = apply_op(second_op, first_num)
        result_set.add(second_num)
        for third_op in buttons:
            if third_op == "[bksp]" and len(str(second_num)) < 2:
                continue
            third_num = apply_op(third_op, second_num)
            result_set.add(third_num)
# print(result_set)
print(sum(result_set))

# iterative
visited = {0}
to_do = [0]
while len(to_do) > 0:
    current = to_do.pop()
    for op in buttons:
        next_val = apply_op(op, current)
        if len(str(next_val)) > 4:
            next_val = current
        if next_val in visited:
            continue
        else:
            visited.add(next_val)
            to_do.append(next_val)
print(sum(visited))


# recursive
def explore(current: int, buttons: set[str], visited: set[int]) -> None:
    if current in visited:
        return

    visited.add(current)

    for op in buttons:
        next_val = apply_op(op, current)
        explore(next_val, buttons, visited)


visited: set[int] = set()
sys.setrecursionlimit(10001)
explore(0, buttons, visited)
print(sum(visited))
