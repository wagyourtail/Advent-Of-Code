from pathlib import Path
from math import sqrt
import numpy as np
import sympy as sp

def main():
    file = Path(__file__).parent / "input" / "part1.txt"
    data = file.read_text().strip()

    conn = {}
    connections = data.split('\n')
    for connection in connections:
        light, connections = connection.split('-')
        connections = connections.split(',')
        if light not in conn:
            conn[light] = []
        for c in connections:
            conn[light].append(c)
            if c not in conn:
                conn[c] = []
            conn[c].append(light)

    side_len = int(sqrt(len(conn)))
    
    grid: list[list[str|None]] = [[None for i in range(side_len)] for j in range(side_len)]

    connections = list(sorted(conn.items(), key=lambda x: -len(x[1])))
    first, conn = connections.pop()
    grid[0][0] = first
    grid[1][0] = conn[0]
    grid[0][1] = conn[1]

    for t in range(1, side_len * 2): # part2 added *2
        for i in range(t + 1):
            j = t - i

            # part2 added check
            if i >= side_len or j >= side_len:
                continue

            # above = (i, j - 1)
            # left = (i - 1, j)
            # prev = (i - 1, j - 1)
            if j == 0:
                for s, (n, conn) in enumerate(connections):
                    if len(conn) == 4: continue
                    if grid[i - 1][j] in conn:
                        grid[i][j] = n
                        del connections[s]
                        break
                else:
                    raise Exception(f"didn't find for ({i}, {j}), left: {grid[i - 1][j]}")
            elif i == 0:
                for s, (n, conn) in enumerate(connections):
                    if len(conn) == 4: continue
                    if grid[i][j - 1] in conn:
                        grid[i][j] = n
                        del connections[s]
                        break
                else:
                    raise Exception(f"didn't find for ({i}, {j}), above: {grid[i][j - 1]}")
            else:
                for s, (n, conn) in enumerate(connections):
                    if grid[i - 1][j] in conn and grid[i][j - 1] in conn:
                        grid[i][j] = n
                        del connections[s]
                        break
                else:
                    raise Exception(f"didn't find for ({i}, {j}), above: {grid[i][j - 1]}, left: {grid[i - 1][j]}")

    print("p1:", grid[side_len // 2][side_len // 2])

    # part2
    coords = {}
    for i in range(side_len):
        for j in range(side_len):
            coords[grid[i][j]] = (i, j)

    # with open("test.csv", 'w') as s:
    #     for line in grid:
    #         s.write(",".join(line))
    #         s.write("\n")

    # coord_map = {
    #     coords['1']: (11, 20), 
    #     coords['2']: (10, 22), 
    #     coords['3']: (12, 20)
    # }
    coord_map = {
        coords['1']: (47, 30), 
        coords['2']: (29, 59), 
        coords['3']: (56, 35)
    }

    home = np.array([*coords['1'], *coord_map[coords['1']]])

    vec_a = np.array([*coords['2'], *coord_map[coords['2']]]) - home
    vec_b = np.array([*coords['3'], *coord_map[coords['3']]]) - home

    basis, _ = sp.Matrix([vec_a, vec_b]).rref()
    B = basis[:, 2:]

    v = sp.Matrix([np.array(coords['2026']) - home[:2]])
    mapped = v * B

    print("p2: ", end="")
    print(*(np.array(mapped)[0] + home[2:]), sep=",")
    
if __name__ == "__main__":
    main()