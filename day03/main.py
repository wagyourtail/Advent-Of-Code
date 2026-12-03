from pathlib import Path
from math import prod

def print_square(square, dims):
    for i in range(0, dims[0] + 1):
        for j in range(0, dims[1] + 1):
            if (i, j) in square:
                print(square.index((i, j)) + 1, end="")
            else:
                print(".", end="")
        print()

def main():
    file = Path(__file__).parent / "input" / "part1.txt"
    data = file.read_text().strip()

    vertexes = []
    for (i, line) in enumerate(data.split("\n")):
        for (j, t) in enumerate(line):
            if t == '#':
                vertexes.append((i, j))

    squares = set()
    for (i, j) in vertexes:
        for size in range(1, data.count("\n") + 1):
            top_left = (i, j)
            top_right = (i, j + size)
            bottom_left = (i + size, j)
            bottom_right = (i + size, j + size)
            if top_right in vertexes and bottom_left in vertexes and bottom_right in vertexes:
                squares.add((top_left, top_right, bottom_left, bottom_right))

    print("part1", len(squares))

    i_max = data.count("\n")
    j_max = len(data.split("\n")[0])

    for (i, j) in vertexes:
        for dy in range(1, i_max - i + 1):
            for dx in range(1, j_max - j + 1):
                top_left = (i, j)
                top_right = (i + dy, j + dx)
                bottom_left = (top_right[0] + dx, top_right[1] - dy)
                bottom_right = (bottom_left[0] - dy, bottom_left[1] - dx)
                if top_right in vertexes and bottom_left in vertexes and bottom_right in vertexes:
                    squares.add((top_left, top_right, bottom_left, bottom_right))

    print("part2", len(squares))
    
if __name__ == "__main__":
    main()