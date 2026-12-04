from pathlib import Path
from math import prod
import re

def compress(barcode):
    # take full length, attempt each size, fail on failures
    for i in range(1, len(barcode)):
        splits = re.findall(".{1,%s}" %(i), barcode)
        r = ["?"]*i
        for split in splits:
            for j in range(len(split)):
                if r[j] != "?" and split[j] != "?" and r[j] != split[j]:
                    break
                if split[j] != "?":
                    r[j] = split[j]
            else:
                continue
            break
        else:
            return "".join(r)
    return barcode
        

def main():
    file = Path(__file__).parent / "input" / "part1.txt"
    data = file.read_text().strip()

    t = 0
    for (i, line) in enumerate(data.split("\n")):
        barcode = line.strip()
        compressed = compress(barcode)
        print(f"{i+1}: {compressed}")
        t += len(compressed)
    print(t)

    compressed = compress(data.replace("\n", ""))
    print(compressed)
    print(len(compressed))


if __name__ == "__main__":
    main()