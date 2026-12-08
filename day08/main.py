from functools import cache
from pathlib import Path
import math



def password_gen(seed):
    n = 1
    i = 0
    while True:
        if i < len(seed):
            yield seed[i]
            i += 1
        else:
            seed = seed + seed[n-1:n-1+n][::-1]
            n += 1


@cache
def seed_decompress(seed, i):
    if i < len(seed):
        return seed[i]
    i -= len(seed)
    n = (math.isqrt(8*(i+1)) + 1) // 2
    t = n*(n+1)//2
    return seed_decompress(seed, n+t-i-2)

def main():
    file = Path(__file__).parent / "input" / "part1.txt"
    data = file.read_text().strip()

    data = data.split('\n')
    
    seed = data[0].split()[-1]
    start = int(data[1].split()[-1])
    length = int(data[2].split()[-1])

    pw = password_gen(seed)
    s = ""
    for i in range(0, start - 1):
        s += next(pw)

    password = [next(pw) for i in range(0, length)]
    print("p1:", "".join(password))


    print(*(seed_decompress(seed, i-1) for i in range(100000000000000 + start, 100000000000000 + start + length)), sep="")


if __name__ == "__main__":
    main()