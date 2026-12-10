import itertools
import math
from pathlib import Path
from functools import cache
from math import prod
from queue import PriorityQueue

from tqdm import tqdm


@cache
def _dijkstra_tree(board: tuple[str, ...], source: tuple[int, int]):
    directions = (
        ("L", -1, 0),
        ("R", 1, 0),
        ("U", 0, -1),
        ("D", 0, 1),
    )
    distance = {source: 0}
    previous = {}
    queue = PriorityQueue()
    queue.put((0, 0, source))
    order = 1

    while not queue.empty():
        current_distance, _, current = queue.get()
        if current_distance != distance[current]:
            continue

        x, y = current
        for direction, dx, dy in directions:
            neighbor = (x + dx, y + dy)
            nx, ny = neighbor
            if not (0 <= ny < len(board) and 0 <= nx < len(board[ny])):
                continue
            if board[ny][nx] not in "@.S":
                continue

            next_distance = current_distance + 1
            if next_distance >= distance.get(neighbor, float("inf")):
                continue
            distance[neighbor] = next_distance
            previous[neighbor] = (current, direction)
            queue.put((next_distance, order, neighbor))
            order += 1

    return distance, previous


# take source/dest and return (L/R/U/D, (px, py)) where px,py is position after update
@cache
def djikstra(board, source, dest) -> list[tuple[str, tuple[int, int]]]:
    def in_bounds(position):
        x, y = position
        return 0 <= y < len(board) and 0 <= x < len(board[y])

    if not board or not in_bounds(source) or not in_bounds(dest):
        raise ValueError("Source and destination must be within the board")
    if board[source[1]][source[0]] not in "@.S":
        raise ValueError("Source must be on a walkable cell (@, ., or S)")
    if board[dest[1]][dest[0]] not in "@.S":
        raise ValueError("Destination must be on a walkable cell (@, ., or S)")

    distance, previous = _dijkstra_tree(board, source)

    if dest not in distance:
        return []

    path = []
    current = dest
    while current != source:
        prior, direction = previous[current]
        path.append((direction, current))
        current = prior
    path.reverse()
    return path


def djikstra_synchronized(board, sources, destinations) -> str | None:
    if not sources or len(sources) != len(destinations):
        raise ValueError("The number of sources and destinations must be equal and nonzero")

    def is_walkable(position):
        x, y = position
        return (
            0 <= y < len(board)
            and 0 <= x < len(board[y])
            and board[y][x] in "@.S"
        )

    if len(set(sources)) != len(sources) or len(set(destinations)) != len(destinations):
        raise ValueError("Sources and destinations must each be unique")
    if not all(is_walkable(position) for position in (*sources, *destinations)):
        raise ValueError("Every source and destination must be on a walkable cell")

    if not board or any(len(row) != len(board[0]) for row in board):
        raise ValueError("Board must be a non-empty rectangle")

    width = len(board[0])
    walkable_mask = 0
    move_masks = [0, 0, 0, 0]
    directions = (
        ("L", -1, 0, -1),
        ("R", 1, 0, 1),
        ("U", 0, -1, -width),
        ("D", 0, 1, width),
    )
    for y, row in enumerate(board):
        for x, symbol in enumerate(row):
            if symbol in "@.S":
                cell = y * width + x
                walkable_mask |= 1 << cell
                for index, (_, dx, dy, _) in enumerate(directions):
                    nx, ny = x + dx, y + dy
                    if (
                        0 <= ny < len(board)
                        and 0 <= nx < width
                        and board[ny][nx] in "@.S"
                    ):
                        move_masks[index] |= 1 << cell

    board_key = tuple("".join(row) for row in board)
    goal_cells = [y * width + x for x, y in destinations]
    distance_to_goals = []
    for x, y in destinations:
        distances, _ = _dijkstra_tree(board_key, (x, y))
        distance_to_goals.append([
            distances.get((cell % width, cell // width), float("inf"))
            for cell in range(width * len(board))
        ])

    start = sum(1 << (y * width + x) for x, y in sources)
    goal = sum(1 << cell for cell in goal_cells)
    agent_count = len(sources)
    previous: dict[int, tuple[int, str] | None] = {start: None}
    distance = {start: 0}
    heuristic_cache = {}

    def heuristic(state):
        if state in heuristic_cache:
            return heuristic_cache[state]

        positions = []
        remaining = state
        while remaining:
            bit = remaining & -remaining
            positions.append(bit.bit_length() - 1)
            remaining ^= bit

        costs = [
            [distance_to_goals[goal_index][cell] for goal_index in range(agent_count)]
            for cell in positions
        ]
        thresholds = sorted({
            cost
            for row in costs
            for cost in row
            if cost != float("inf")
        })

        def has_matching(max_distance):
            matched_goal = [-1] * agent_count

            def assign(position_index, seen):
                for goal_index, cost in enumerate(costs[position_index]):
                    if cost > max_distance or seen[goal_index]:
                        continue
                    seen[goal_index] = True
                    if (
                        matched_goal[goal_index] < 0
                        or assign(matched_goal[goal_index], seen)
                    ):
                        matched_goal[goal_index] = position_index
                        return True
                return False

            position_order = sorted(
                range(agent_count),
                key=lambda index: sum(cost <= max_distance for cost in costs[index]),
            )
            return all(
                assign(position_index, [False] * agent_count)
                for position_index in position_order
            )

        low, high = 0, len(thresholds) - 1
        if high < 0 or not has_matching(thresholds[high]):
            heuristic_cache[state] = float("inf")
            return float("inf")
        while low < high:
            middle = (low + high) // 2
            if has_matching(thresholds[middle]):
                high = middle
            else:
                low = middle + 1
        heuristic_cache[state] = thresholds[low]
        return thresholds[low]

    queue = PriorityQueue()
    queue.put((heuristic(start), 0, 0, start))
    order = 1

    while not queue.empty():
        _, current_distance, _, current = queue.get()
        if current_distance != distance[current]:
            continue
        if current == goal:
            break

        for index, (command, _, _, shift) in enumerate(directions):
            movable = current & move_masks[index]
            if shift > 0:
                moved = movable << shift
            else:
                moved = movable >> -shift
            next_state = moved | (current & (walkable_mask ^ move_masks[index]))
            next_distance = current_distance + 1
            if (
                next_state.bit_count() != agent_count
                or next_distance >= distance.get(next_state, float("inf"))
            ):
                continue
            remaining_cost = heuristic(next_state)
            if remaining_cost == float("inf"):
                continue
            distance[next_state] = next_distance
            previous[next_state] = (current, command)
            queue.put((next_distance + remaining_cost, next_distance, order, next_state))
            order += 1

    if goal not in previous:
        return None

    commands = []
    current = goal
    while current != start:
        prior, command = previous[current] # type: ignore
        commands.append(command)
        current = prior
    commands.reverse()
    return "".join(commands)



def main():
    file = Path(__file__).parent / "input" / "part1.txt"
    data = file.read_text().strip()

    totals = []
    totals_p2 = []
    for data in data.split("\n\n"):
        board = [list(line) for line in data.split('\n')]
        board = tuple("".join(row) for row in board)

        sources = []
        destinations = []

        for py in range(len(board)):
            for px in range(len(board[py])):
                sym = board[py][px]
                if sym == '@':
                    sources.append((px, py))
                if sym == 'S':
                    destinations.append((px, py))

        t = None
        for dest in itertools.combinations(destinations, len(destinations)):
            total = 0
            for s, d in zip(sources, dest):
                path = djikstra(board, s, d)
                if len(path) == 0:
                    break
                total += len(path)
            else:
                if t is None or total < t:
                    t = total
        totals.append(t)


        commands = djikstra_synchronized(board, sources, destinations)
        if commands is None:
            raise ValueError("No shared command string reaches all destinations")
        totals_p2.append(len(commands))
        
    print(math.prod(totals))
    print(math.prod(totals_p2))




if __name__ == "__main__":
    main()