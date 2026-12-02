from itertools import pairwise
from pathlib import Path
from math import prod

distances = {}
for i in "roygbv":
    distances[i] = {}
    for j in "roygbv":
        if i == j:
            distances[i][j] = 6
        else:
            distances[i][j] = ("roygbv".index(j) - "roygbv".index(i)) % 6

def main():
    file = Path(__file__).parent / "input" / "part1.txt"
    data = file.read_text().strip()

    data = ["r", *data]

    t = 0
    for l,n in pairwise(data):
        t += distances[l][n]
    print("part1", t)

    data = "r"*data.count("r") + "v"*data.count("v") + "b"*data.count("b") + "g"*data.count("g") + "y"*data.count("y") + "o"*data.count("o")
    t = 0
    for l,n in pairwise(data):
        t += distances[l][n]
    print("part2", t)

    
if __name__ == "__main__":
    main()