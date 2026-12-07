from pathlib import Path
import re
import numpy as np
import sympy as sp

def part1():
    file = Path(__file__).parent / "input" / "part1.txt"
    data = file.read_text().strip()

    coords = {}

    for line in data.split('\n'):
        absolute = re.match(r"^(.+) is at ([+-]?\d+),([+-]?\d+)$", line)
        relative = re.match(r"^(.+) is ([+-]?\d+),([+-]?\d+) from (.+)$", line)
        between = re.match(r"^(.+) is between (.+) and (.+)", line)

        if absolute:
            name,x,y = absolute.groups()
            x=int(x)
            y=int(y)
            coords[name] = lambda x=x,y=y: np.array([x,y])
        elif relative:
            name,dx,dy,frm = relative.groups()
            dx=int(dx)
            dy=int(dy)
            coords[name] = lambda dx=dx,dy=dy,frm=frm: np.array([dx,dy])+coords[frm]()
        elif between:
            name,a,b = between.groups()
            coords[name] = lambda a=a,b=b: (coords[a]()+coords[b]())//2
        else:
            raise Exception(line)

    print("p1: ", end="")
    print(*coords["SHOVEL"](), sep=",")

def part2():
    file = Path(__file__).parent / "input" / "part1.txt"
    data = file.read_text().strip()

    syms = {}
    eqs = []

    def get_sym(node_name):
        if node_name not in syms:
            syms[node_name] = sp.symbols(f"{node_name}_x {node_name}_y")
        return syms[node_name]
    
    for line in data.split('\n'):
        absolute = re.match(r"^(.+) is at ([+-]?\d+),([+-]?\d+)$", line)
        relative = re.match(r"^(.+) is ([+-]?\d+),([+-]?\d+) from (.+)$", line)
        between = re.match(r"^(.+) is between (.+) and (.+)$", line)

        if absolute:
            name, x, y = absolute.groups()
            nx, ny = get_sym(name)
            eqs.append(sp.Eq(nx, int(x)))
            eqs.append(sp.Eq(ny, int(y)))

        elif relative:
            name, dx, dy, frm = relative.groups()
            nx, ny = get_sym(name)
            fx, fy = get_sym(frm)
            eqs.append(sp.Eq(nx, fx + int(dx)))
            eqs.append(sp.Eq(ny, fy + int(dy)))

        elif between:
            name, a, b = between.groups()
            nx, ny = get_sym(name)
            ax, ay = get_sym(a)
            bx, by = get_sym(b)
            eqs.append(sp.Eq(nx, (ax + bx) / 2))
            eqs.append(sp.Eq(ny, (ay + by) / 2))

        else:
            raise Exception(f"Unmatched line: {line}")

    all_vars = [coord for pair in syms.values() for coord in pair]

    sol_set = sp.linsolve(eqs, all_vars)
    sol_tuple = list(sol_set)[0] # type: ignore
    results = dict(zip(all_vars, sol_tuple))

    sx, sy = syms["X"]
    print(f"p2: {results[sx]},{results[sy]}")



def main():
    part1()
    part2()

if __name__ == "__main__":
    main()