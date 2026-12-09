from math import isqrt
from pathlib import Path

input_path = Path("input")
# input_path = Path("input_example")
inp = {
    w: c for line in input_path.read_text().splitlines() for w, c in [line.split(": ")]
}
password = inp["Seed"]
start = int(inp["Password start"])
length = int(inp["Password length"])
password_end = start - 1 + length
password = password + password[0]
i = 2
while len(password) < password_end:
    piece_start = i - 1
    piece_end = piece_start + i
    piece = password[piece_start:piece_end]
    i += 1
    password += piece[::-1]
print(password[start - 1 : password_end])


# for 100 trillions of chars we would need around 100 TB of memory, so we can't bruteforce this (okay, Sam, YOU can)
# every char originally comes from the seed
# we can easily find the indexes of the seeked password
# we need to understand, at what step did the index come about, to trace it back to the seed
# let delta be how far past the initial seed the index sits
# the total number of characters appended across steps 1 through g is the g-th triangular number g*(g+1)/2
# delta is somethere between T(g-1) and T(g)
# (g * (g - 1)) / 2 <= delta < (g * (g + 1)) / 2
# to find integer g we take isqrt
# to find the position in group we subtract the number of added chars from the delta
# The first appended character (in_group_position = 0) came from the last index of the source slice: 2g - 2
# and we jump until we arrive at the seed's original

new_start = start + 100000000000000
seed = inp["Seed"]
seed_length = len(seed)
new_password = []
for i in range(new_start - 1, new_start + length - 1):
    j = i
    while j not in range(seed_length):
        delta = j - seed_length
        group = (1 + isqrt(8 * delta + 1)) // 2
        in_group_position = delta - group * (group - 1) / 2
        j = int(2 * group - 2 - in_group_position)
    new_password.append(seed[j])

print("".join(new_password))
