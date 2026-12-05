from functools import cache
from pathlib import Path
from math import prod
import re
from itertools import permutations

def decode_buttons(data):
    value = "0"
    for button in data.split():
        value = apply_button(decode_button(button), value)

    return value

def decode_button(button):
    value = re.match(r"\[(?:(?:(\*|\/)|(\d)->|)(\d)|(oct)|(bksp))\]", button)
    if value:
        return value.groups()
    raise ValueError(f"Invalid button: {button}")

@cache
def apply_button(button, value):
    (op, rep, i, oc, bksp) = button

    orig = value

    if op:
        if op == '*':
            if value == '':
                value = "0"
            value = str(int(value) * int(i))
        elif op == '/':
            if value == '':
                value = "0"
            value = str(int(value) // int(i))
    elif rep:
        value = value.replace(rep, i)
    elif oc:
        if value == '':
            value = "0"
        value = oct(int(value))[2:]
    elif bksp:
        value = value[:-1]
    elif value == '0':
        value = i
    else:
        value += i

    if len(value) > 4:
        return orig

    if value == '':
        return '0'
    return value

def main():
    file = Path(__file__).parent / "input" / "part1.txt"
    data = file.read_text().strip()
    buttons = data.split()
    combos: dict[str, tuple[str,...]] = {'0': ()}
    for i in range(0, 3):
        for combo in permutations(buttons * 3, i + 1):
            decoded = decode_buttons(" ".join(combo))
            if decoded not in combos:
                combos[decoded] = combo
    
    for (i, line) in combos.items():
        print(f"{i}: {''.join(line)}")

    print(sum(int(k) for k in combos.keys()))

    # part 2
    found = True
    while found:
        found = False
        for button in buttons:
            for (value, combo) in dict(combos).items():
                new_value = apply_button(decode_button(button), value)
                if new_value not in combos:
                    combos[new_value] = (*combo, button)
                    found = True
                    # print(f"{new_value}: {' '.join(combos[new_value])}")

    print(sum(int(k) for k in combos.keys()))

if __name__ == "__main__":
    main()