from pathlib import Path
from math import prod
from copy import deepcopy
from multiprocessing import Pool, cpu_count
from collections import deque

TRACES = '|-F7LJ'

CONNECT_LEFT = '-J7.'
CONNECT_RIGHT = '-FL.'
CONNECT_UP = '|LJ.'
CONNECT_DOWN = '|F7.'
PORTS = {
    '-': 0b0011,
    '|': 0b1100,
    'F': 0b1010,
    '7': 0b1001,
    'L': 0b0110,
    'J': 0b0101,
}
DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))
OPPOSITE = (1, 0, 3, 2)
SYMBOL_INDEX = {sym: i for i, sym in enumerate(TRACES)}
PORT_CANDIDATES = tuple(
    sum(1 << SYMBOL_INDEX[sym] for sym in TRACES if PORTS[sym] & (1 << direction))
    for direction in range(4)
)
ALL_SYMBOLS = (1 << len(TRACES)) - 1
SUPPORT_MASKS = tuple(
    tuple(
        sum(
            1 << SYMBOL_INDEX[other]
            for other in TRACES
            if bool(PORTS[sym] & (1 << direction))
            == bool(PORTS[other] & (1 << OPPOSITE[direction]))
        )
        for sym in TRACES
    )
    for direction in range(4)
)

def propagate(board: list[list[str]]):
    board = deepcopy(board)
    changed = True
    while changed:
        changed = False
        for py in range(len(board)):
            for px in range(len(board[py])):
                current = board[py][px]
                if current != '.': continue

                left = '#' if px == 0 else board[py][px - 1]
                right = '#' if px == len(board[py]) - 1 else board[py][px + 1]
                above = '#' if py == 0 else board[py - 1][px]
                below = '#' if py == len(board) - 1 else board[py + 1][px]

                valid = ""
                for sym in TRACES:
                    if sym in CONNECT_LEFT and left not in CONNECT_RIGHT:
                        continue
                    if sym in CONNECT_RIGHT and right not in CONNECT_LEFT:
                        continue
                    if sym in CONNECT_UP and above not in CONNECT_DOWN:
                        continue
                    if sym in CONNECT_DOWN and below not in CONNECT_UP:
                        continue
                    if sym not in CONNECT_LEFT and left in CONNECT_RIGHT and left != '.':
                        continue
                    if sym not in CONNECT_RIGHT and right in CONNECT_LEFT and right != '.':
                        continue
                    if sym not in CONNECT_UP and above in CONNECT_DOWN and above != '.':
                        continue
                    if sym not in CONNECT_DOWN and below in CONNECT_UP and below != '.':
                        continue
                    valid += sym

                if len(valid) == 0:
                    return False
                if len(valid) == 1:
                    board[py][px] = valid
                    changed = True
    return board


def _valid_symbols(board, px, py):
    left = '#' if px == 0 else board[py][px - 1]
    right = '#' if px == len(board[py]) - 1 else board[py][px + 1]
    above = '#' if py == 0 else board[py - 1][px]
    below = '#' if py == len(board) - 1 else board[py + 1][px]
    adjacent = (left, right, above, below)

    valid = []
    for sym in TRACES:
        for direction, neighbor in enumerate(adjacent):
            if neighbor == '.':
                continue
            has_port = bool(PORTS[sym] & (1 << direction))
            neighbor_has_port = (
                neighbor in TRACES
                and bool(PORTS[neighbor] & (1 << OPPOSITE[direction]))
            )
            if has_port != neighbor_has_port:
                break
        else:
            valid.append(sym)
    return valid


def _topology_possible(board, open_count):
    height, width = len(board), len(board[0])
    cell_count = height * width
    domains = [0] * cell_count
    neighbors = [[] for _ in range(cell_count)]

    for py in range(height):
        for px in range(width):
            cell = py * width + px
            sym = board[py][px]
            if sym == '#':
                continue

            if sym == '.':
                for candidate in _valid_symbols(board, px, py):
                    domains[cell] |= 1 << TRACES.index(candidate)
            else:
                domains[cell] = 1 << TRACES.index(sym)

            if not domains[cell]:
                return False

            for direction, (dx, dy) in enumerate(DIRECTIONS):
                nx, ny = px + dx, py + dy
                if 0 <= nx < width and 0 <= ny < height and board[ny][nx] != '#':
                    neighbors[cell].append((ny * width + nx, direction))

    queue = deque(
        (cell, neighbor, direction)
        for cell, adjacent_cells in enumerate(neighbors)
        for neighbor, direction in adjacent_cells
    )
    while queue:
        cell, neighbor, direction = queue.popleft()
        old_domain = domains[cell]
        new_domain = 0
        for symbol_index in range(len(TRACES)):
            bit = 1 << symbol_index
            if old_domain & bit and SUPPORT_MASKS[direction][symbol_index] & domains[neighbor]:
                new_domain |= bit
        if new_domain == old_domain:
            continue
        if not new_domain:
            return False
        domains[cell] = new_domain
        for adjacent, adjacent_direction in neighbors[cell]:
            if adjacent != neighbor:
                queue.append((adjacent, cell, OPPOSITE[adjacent_direction]))

    possible_ports = [0] * cell_count
    parent = list(range(cell_count))
    component_size = [1] * cell_count
    forced_degree = [0] * cell_count

    def find(cell):
        while parent[cell] != cell:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    for cell, domain in enumerate(domains):
        if not domain:
            continue
        for neighbor, direction in neighbors[cell]:
            if neighbor < cell:
                continue

            opposite = OPPOSITE[direction]
            cell_ports = PORT_CANDIDATES[direction]
            neighbor_ports = PORT_CANDIDATES[opposite]
            neighbor_domain = domains[neighbor]

            if domain & cell_ports and neighbor_domain & neighbor_ports:
                possible_ports[cell] |= 1 << direction
                possible_ports[neighbor] |= 1 << opposite

            if not domain & (ALL_SYMBOLS ^ cell_ports) and not neighbor_domain & (ALL_SYMBOLS ^ neighbor_ports):
                forced_degree[cell] += 1
                forced_degree[neighbor] += 1
                if forced_degree[cell] > 2 or forced_degree[neighbor] > 2:
                    return False

                cell_root = find(cell)
                neighbor_root = find(neighbor)
                if cell_root == neighbor_root:
                    if component_size[cell_root] < open_count:
                        return False
                else:
                    parent[cell_root] = neighbor_root
                    component_size[neighbor_root] += component_size[cell_root]

    start = next((cell for cell, domain in enumerate(domains) if domain), -1)
    if start < 0:
        return False
    for cell, domain in enumerate(domains):
        if domain and possible_ports[cell].bit_count() < 2:
            return False

    seen = bytearray(cell_count)
    seen[start] = 1
    stack = [start]
    reached = 0
    while stack:
        cell = stack.pop()
        reached += 1
        for neighbor, direction in neighbors[cell]:
            if possible_ports[cell] & (1 << direction) and not seen[neighbor]:
                seen[neighbor] = 1
                stack.append(neighbor)
    return reached == open_count


def _exit_direction(sym, direction):
    if direction == 0:
        if sym == '|': return 0
        if sym == 'F': return 1
        if sym == '7': return 3
    elif direction == 1:
        if sym == '-': return 1
        if sym == '7': return 2
        if sym == 'J': return 0
    elif direction == 2:
        if sym == '|': return 2
        if sym == 'J': return 3
        if sym == 'L': return 1
    elif direction == 3:
        if sym == '-': return 3
        if sym == 'L': return 0
        if sym == 'F': return 2
    return None


def _dfs_branch(args):
    board, px, py, direction, path, visited, sym, open_count = args
    board[py][px] = sym
    return dfs(board, px, py, direction, path, open_count=open_count, visited=visited)


def dfs(board: list[list[str]], px=0, py=0, dir=0, path=None, parallel=False, open_count=None, visited=None):
    board = deepcopy(board)
    path = [] if path is None else path.copy()
    visited = set(path) if visited is None else visited.copy()
    if open_count is None:
        open_count = sum(sym != '#' for row in board for sym in row)
    if not _topology_possible(board, open_count):
        return [], board

    assignments = []
    decisions = []
    parallel_pending = parallel

    def restore(path_length, assignment_length):
        while len(path) > path_length:
            visited.remove(path.pop())
        while len(assignments) > assignment_length:
            x, y = assignments.pop()
            board[y][x] = '.'

    def try_next(frame):
        x, y, _, options = frame[:4]
        while frame[4] < len(options):
            restore(frame[5], frame[6])
            sym = options[frame[4]]
            frame[4] += 1
            board[y][x] = sym
            assignments.append((x, y))
            if _topology_possible(board, open_count):
                return True
        restore(frame[5], frame[6])
        return False

    def backtrack():
        while decisions:
            frame = decisions[-1]
            if try_next(frame):
                return frame[0], frame[1], frame[2]
            decisions.pop()
        return None

    while True:
        if not (0 <= py < len(board) and 0 <= px < len(board[py])):
            next_state = backtrack()
            if next_state is None:
                return [], board
            px, py, dir = next_state
            continue

        sym = board[py][px]
        if (px, py) in visited:
            if (
                (px, py) == (0, 0)
                and len(path) == open_count
                and _exit_direction(sym, dir) is not None
            ):
                return path, board
            next_state = backtrack()
            if next_state is None:
                return [], board
            px, py, dir = next_state
            continue

        if sym == '#':
            next_state = backtrack()
            if next_state is None:
                return [], board
            px, py, dir = next_state
            continue

        if sym == '.':
            options = [
                candidate for candidate in _valid_symbols(board, px, py)
                if _exit_direction(candidate, dir) is not None
            ]
            if not options:
                next_state = backtrack()
                if next_state is None:
                    return [], board
                px, py, dir = next_state
                continue

            if parallel_pending and len(options) > 1:
                branches = [
                    (board, px, py, dir, path, visited, candidate, open_count)
                    for candidate in options
                ]
                with Pool(processes=min(len(branches), cpu_count() or 1)) as pool:
                    for result in pool.imap_unordered(_dfs_branch, branches):
                        if len(result[0]) == open_count:
                            pool.terminate()
                            return result
                return [], board

            if len(options) == 1:
                board[py][px] = options[0]
                assignments.append((px, py))
                continue

            frame = [px, py, dir, options, 0, len(path), len(assignments)]
            decisions.append(frame)
            if try_next(frame):
                parallel_pending = False
                continue
            decisions.pop()
            next_state = backtrack()
            if next_state is None:
                return [], board
            px, py, dir = next_state
            continue

        next_dir = _exit_direction(sym, dir)
        if next_dir is None:
            next_state = backtrack()
            if next_state is None:
                return [], board
            px, py, dir = next_state
            continue

        path.append((px, py))
        visited.add((px, py))
        dir = next_dir

        if dir == 0:
            py -= 1
        elif dir == 1:
            px += 1
        elif dir == 2:
            py += 1
        else:
            px -= 1





def time(board):
    total = 0
    for py in range(len(board)):
        for px in range(len(board[py])):
            current = board[py][px]
            if current not in TRACES:
                continue

            base = [2,3,5,7,11,13][TRACES.index(current)]
            factor = 1 + py + (1000 * px)

            total += base * factor

    return total


def main():
    file = Path(__file__).parent / "input" / "part1.txt"
    data = file.read_text().strip()

    board = [list(line) for line in data.split('\n')]

    board = propagate(board)
    if not board:
        raise Exception("failed")

    # print("\n".join("".join(line) for line in board))

    print("p1:", time(board))

    open_count = sum(sym != '#' for row in board for sym in row)
    path, board = dfs(board, parallel=True, open_count=open_count)
    if len(path) != open_count:
        raise ValueError(f"Could not find a loop covering all {open_count} non-# cells")

    # print("\n".join("".join(line) for line in board))

    print("p2:", time(board))


if __name__ == "__main__":
    main()