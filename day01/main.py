from pathlib import Path
from math import prod


def main():
    file = Path(__file__).parent / "input" / "part1.txt"
    data = file.read_text().strip()

    counts = {}
    data = data.split("\n")
    for line in data:
        counts[line] = data.count(line)
    
    top_3 = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:3]
    print("part1", prod(int(x[0]) for x in top_3))

    min_3 = sorted(counts.items(), key=lambda x: x[1])[:3]
    print("part2", prod(int(x[0]) for x in min_3))


if __name__ == "__main__":
    main()