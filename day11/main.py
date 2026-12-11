from pathlib import Path
from math import prod

def main():
    file = Path(__file__).parent / "input" / "part1.txt"
    data = file.read_text().strip()

    acc = 2026

    for line in data.split('\n'):
        line = line.split('=')[1]
        if "if" in line:
            val, expr = line.split("if")
            if eval(expr):
                acc = eval(val)
        else:
            acc = eval(line)

    print(acc)

    # p2: reverse the operations while keeping adjacent solutions as intervals.
    ranges = [(2026, 2026)]

    def intersect(interval, lower=None, upper=None):
        lo, hi = interval
        if lower is not None:
            lo = max(lo, lower)
        if upper is not None:
            hi = min(hi, upper)
        return (lo, hi) if lo <= hi else None

    for line in reversed(data.splitlines()):
        operation = line.split("=", 1)[1]
        val, conditional, condition = operation.partition("if")
        offset = eval(val, {}, {"acc": 0})
        slope = eval(val, {}, {"acc": 1}) - offset
        if slope not in (-1, 1):
            raise ValueError(f"Expected a +/-1 affine operation: {val}")

        if conditional:
            tokens = condition.split()
            if len(tokens) != 3 or tokens[0] != "acc" or tokens[1] not in ("<", ">"):
                raise ValueError(f"Unsupported condition: {condition}")
            comparison, threshold = tokens[1], int(tokens[2])
            if comparison == "<":
                true_bounds: tuple[None, int] | tuple[int, None] = (None, threshold - 1)
                false_bounds: tuple[None, int] | tuple[int, None] = (threshold, None)
            else:
                true_bounds: tuple[None, int] | tuple[int, None] = (threshold + 1, None)
                false_bounds: tuple[None, int] | tuple[int, None] = (None, threshold)

        previous_ranges = []
        for lo, hi in ranges:
            if conditional:
                identity_range = intersect((lo, hi), *false_bounds) # type: ignore
                if identity_range is not None:
                    previous_ranges.append(identity_range)

            if slope == 1:
                inverse_range = (lo - offset, hi - offset)
            else:
                inverse_range = (offset - hi, offset - lo)
            if conditional:
                inverse_range = intersect(inverse_range, *true_bounds) # type: ignore
            if inverse_range is not None:
                previous_ranges.append(inverse_range)

        previous_ranges.sort()
        ranges = []
        for lo, hi in previous_ranges:
            if ranges and lo <= ranges[-1][1] + 1:
                ranges[-1] = (ranges[-1][0], max(ranges[-1][1], hi))
            else:
                ranges.append((lo, hi))

    solution_count = sum(hi - lo + 1 for lo, hi in ranges)
    print(f"Part 2: {solution_count} valid starting values in {len(ranges)} intervals")
    

    print()

if __name__ == "__main__":
    main()