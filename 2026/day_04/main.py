from random import choice

LETTERS = "roygbv"

with open("input_one_barcode") as inp:
    lines = [line.strip() for line in inp if line.strip()]


def build_barcode(instructions: str, intended_barcode: str) -> str:
    length = len(intended_barcode)
    if not instructions or length == 0:
        return ""
    interm = ""
    while len(interm) < length:
        interm += instructions
    return interm[:length]


def check_one_letter(uniq: str) -> bool:
    return len(uniq.replace("?", "")) == 1


def matches_pattern(candidate: str, target: str) -> bool:
    return all(t == "?" or c == t for c, t in zip(candidate, target))


def eval_line(line: str) -> tuple[int, str]:
    uniq = "".join(dict.fromkeys(line))
    known_letters = uniq.replace("?", "")

    if uniq == "?":
        return 1, choice(LETTERS)
    if check_one_letter(uniq):
        return 1, known_letters

    for step in range(2, len(line) + 1):
        instr: list[str] = []
        valid = True

        for i in range(step):
            group = line[i::step]
            group_uniq = "".join(dict.fromkeys(group))
            if group_uniq == "?":
                instr.append(
                    choice(known_letters) if known_letters else choice(LETTERS)
                )
            elif check_one_letter(group_uniq):
                instr.append(group_uniq.replace("?", ""))
            else:
                valid = False
                break

        if not valid:
            continue

        pattern = "".join(instr)
        if matches_pattern(build_barcode(pattern, line), line):
            return step, pattern

    return len(line), line


result = 0
for line in lines:
    n, instr = eval_line(line)
    print(f'{n}: "{line}" -> "{instr}" -> "{build_barcode(instr, line)}"')
    result += n

print(result)
