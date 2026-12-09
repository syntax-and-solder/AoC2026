import argparse
from collections import deque


PRINT_TIMES = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
    "#": 0,
}

PIPE_CONNECTIONS = {
    "|": {(-1, 0), (1, 0)},
    "-": {(0, -1), (0, 1)},
    "F": {(1, 0), (0, 1)},
    "7": {(1, 0), (0, -1)},
    "L": {(-1, 0), (0, 1)},
    "J": {(-1, 0), (0, -1)},
}

PIPE_SYMBOLS = tuple(PIPE_CONNECTIONS)
PIPE_SYMBOL_MASKS = {
    symbol: 1 << index for index, symbol in enumerate(PIPE_SYMBOLS)
}
ALL_PIPE_MASK = (1 << len(PIPE_SYMBOLS)) - 1
PIPE_DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))
REVERSE_DIRECTIONS = (1, 0, 3, 2)
PIPE_DIRECTION_MASKS = tuple(
    sum(
        PIPE_SYMBOL_MASKS[symbol]
        for symbol in PIPE_SYMBOLS
        if direction in PIPE_CONNECTIONS[symbol]
    )
    for direction in PIPE_DIRECTIONS
)


def ProcessInputfile(filename):
    with open(filename, "r", encoding="utf-8") as input_file:
        return [
            list(line.rstrip("\r\n"))
            for line in input_file
            if line.strip()
        ]


def DeduceCellType(board, row_index, column_index):
    if not board or any(len(row) != len(board[0]) for row in board):
        raise ValueError("The board must be a non-empty rectangular grid.")
    if not (0 <= row_index < len(board) and 0 <= column_index < len(board[0])):
        raise IndexError("Cell coordinates are outside the board.")

    cell = board[row_index][column_index]
    if cell != ".":
        if cell != "#" and cell not in PIPE_CONNECTIONS:
            raise ValueError(f"Unknown tile type: {cell!r}")
        return cell

    candidates = []
    for candidate, connections in PIPE_CONNECTIONS.items():
        is_valid = True
        for row_offset, column_offset in (
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1),
        ):
            neighbor_row = row_index + row_offset
            neighbor_column = column_index + column_offset
            connects = (row_offset, column_offset) in connections

            if not (
                0 <= neighbor_row < len(board)
                and 0 <= neighbor_column < len(board[0])
            ):
                if connects:
                    is_valid = False
                    break
                continue

            neighbor = board[neighbor_row][neighbor_column]
            if neighbor == ".":
                continue
            if neighbor == "#":
                if connects:
                    is_valid = False
                    break
                continue
            if neighbor not in PIPE_CONNECTIONS:
                raise ValueError(f"Unknown tile type: {neighbor!r}")

            neighbor_connects = (
                -row_offset,
                -column_offset,
            ) in PIPE_CONNECTIONS[neighbor]
            if connects != neighbor_connects:
                is_valid = False
                break

        if is_valid:
            candidates.append(candidate)

    if not candidates:
        raise ValueError(
            f"No pipe type fits the neighbors of cell "
            f"({row_index}, {column_index})."
        )
    if len(candidates) > 1:
        return None

    return candidates[0]


def FixBoard(board):
    if not board or any(len(row) != len(board[0]) for row in board):
        raise ValueError("The board must be a non-empty rectangular grid.")

    while True:
        changed = False
        for row_index, row in enumerate(board):
            for column_index, cell in enumerate(row):
                if cell != ".":
                    continue

                deduced_type = DeduceCellType(board, row_index, column_index)
                if deduced_type is not None:
                    board[row_index][column_index] = deduced_type
                    changed = True

        if not changed:
            return board


def _BuildPipeDomains(board):
    if not board or any(len(row) != len(board[0]) for row in board):
        raise ValueError("The board must be a non-empty rectangular grid.")

    positions = []
    position_indexes = {}
    domains = []
    for row_index, row in enumerate(board):
        for column_index, cell in enumerate(row):
            position = (row_index, column_index)
            if cell == "#":
                continue
            if cell == ".":
                domain = ALL_PIPE_MASK
            elif cell in PIPE_CONNECTIONS:
                domain = PIPE_SYMBOL_MASKS[cell]
            else:
                raise ValueError(f"Unknown tile type at {position}: {cell!r}")
            position_indexes[position] = len(positions)
            positions.append(position)
            domains.append(domain)

    if not domains:
        raise ValueError("The board has no trace tiles.")

    neighbors = [[] for _ in positions]
    for index, (row_index, column_index) in enumerate(positions):
        position = (row_index, column_index)
        for direction_index, (row_offset, column_offset) in enumerate(
            PIPE_DIRECTIONS
        ):
            neighbor = (
                row_index + row_offset,
                column_index + column_offset,
            )
            neighbor_index = position_indexes.get(neighbor)
            if neighbor_index is None:
                domains[index] &= (
                    ALL_PIPE_MASK ^ PIPE_DIRECTION_MASKS[direction_index]
                )
            else:
                neighbors[index].append((neighbor_index, direction_index))
        if not domains[index]:
            raise ValueError(f"Tile at {position} cannot connect within the board.")

    return domains, neighbors, positions


def _PropagatePipeDomains(domains, neighbors, arcs, trail):
    pending = deque(arcs)
    while pending:
        position, neighbor, direction = pending.popleft()
        position_open = PIPE_DIRECTION_MASKS[direction]
        neighbor_open = PIPE_DIRECTION_MASKS[REVERSE_DIRECTIONS[direction]]
        position_domain = domains[position]
        neighbor_domain = domains[neighbor]

        supported = 0
        if position_domain & position_open and neighbor_domain & neighbor_open:
            supported |= position_domain & position_open
        position_closed = ALL_PIPE_MASK ^ position_open
        neighbor_closed = ALL_PIPE_MASK ^ neighbor_open
        if (
            position_domain & position_closed
            and neighbor_domain & neighbor_closed
        ):
            supported |= position_domain & position_closed

        if supported == position_domain:
            continue
        if not supported:
            return False
        trail.append((position, position_domain))
        domains[position] = supported
        for other, other_direction in neighbors[position]:
            if other != neighbor:
                pending.append(
                    (
                        other,
                        position,
                        REVERSE_DIRECTIONS[other_direction],
                    )
                )
    return True


def _CanFormSingleCircuit(domains, neighbors):
    possible_neighbors = [set() for _ in domains]
    forced_neighbors = [set() for _ in domains]

    for position, adjacent in enumerate(neighbors):
        for neighbor, direction in adjacent:
            if position > neighbor:
                continue

            position_open = PIPE_DIRECTION_MASKS[direction]
            neighbor_open = PIPE_DIRECTION_MASKS[REVERSE_DIRECTIONS[direction]]
            can_connect = bool(
                domains[position] & position_open
                and domains[neighbor] & neighbor_open
            )
            can_disconnect = bool(
                domains[position] & (ALL_PIPE_MASK ^ position_open)
                and domains[neighbor] & (ALL_PIPE_MASK ^ neighbor_open)
            )

            if not can_connect and not can_disconnect:
                return False
            if can_connect:
                possible_neighbors[position].add(neighbor)
                possible_neighbors[neighbor].add(position)
            if not can_disconnect:
                forced_neighbors[position].add(neighbor)
                forced_neighbors[neighbor].add(position)

    if any(len(adjacent) < 2 for adjacent in possible_neighbors):
        return False
    if any(len(adjacent) > 2 for adjacent in forced_neighbors):
        return False

    connected = set()
    pending = [0]
    while pending:
        position = pending.pop()
        if position in connected:
            continue
        connected.add(position)
        pending.extend(possible_neighbors[position] - connected)
    if len(connected) != len(domains):
        return False

    checked = set()
    for start in range(len(domains)):
        if start in checked:
            continue
        component = set()
        pending = [start]
        while pending:
            position = pending.pop()
            if position in component:
                continue
            component.add(position)
            pending.extend(forced_neighbors[position] - component)
        checked.update(component)
        if len(component) < len(domains) and all(
            len(forced_neighbors[position]) == 2 for position in component
        ):
            return False
    return True


def _SearchPipeDomains(domains, neighbors, trail):
    if not _CanFormSingleCircuit(domains, neighbors):
        return False

    undecided = [index for index, domain in enumerate(domains) if domain.bit_count() > 1]
    if not undecided:
        return True

    position = min(
        undecided,
        key=lambda cell: (
            domains[cell].bit_count(),
            -len(neighbors[cell]),
        ),
    )
    for symbol_index in range(len(PIPE_SYMBOLS)):
        symbol = 1 << symbol_index
        if not domains[position] & symbol:
            continue

        trail_mark = len(trail)
        trail.append((position, domains[position]))
        domains[position] = symbol
        arcs = [
            (
                neighbor,
                position,
                REVERSE_DIRECTIONS[direction],
            )
            for neighbor, direction in neighbors[position]
        ]
        if _PropagatePipeDomains(domains, neighbors, arcs, trail):
            if _SearchPipeDomains(domains, neighbors, trail):
                return True

        while len(trail) > trail_mark:
            changed_position, previous_domain = trail.pop()
            domains[changed_position] = previous_domain

    return False


def FixBoardSingleCircuit(board):
    candidate_board = [row[:] for row in board]
    FixBoard(candidate_board)
    domains, neighbors, positions = _BuildPipeDomains(candidate_board)
    arcs = [
        (position, neighbor, direction)
        for position, adjacent in enumerate(neighbors)
        for neighbor, direction in adjacent
    ]
    trail = []
    if not _PropagatePipeDomains(domains, neighbors, arcs, trail):
        raise ValueError("No assignment forms a single connected circuit.")
    trail.clear()

    if not _SearchPipeDomains(domains, neighbors, trail):
        raise ValueError("No assignment forms a single connected circuit.")

    for index, (row_index, column_index) in enumerate(positions):
        symbol_index = domains[index].bit_length() - 1
        candidate_board[row_index][column_index] = PIPE_SYMBOLS[symbol_index]
    return candidate_board

def CountPrintTimes(board):
    # Placeholder for the actual implementation of CountPrintTimes
    total_time = 0
    for row_index, row in enumerate(board):
        for column_index, cell in enumerate(row):
            print(
                f"Cell {cell!r} at "
                f"(x={column_index}, y={row_index})"
            )
            # time for each cell is 
            cell_time = PRINT_TIMES.get(cell, 0) * (1 + (row_index )+ (1000* (column_index)))
            print(f"Estimated time for cell: {cell_time}")
            total_time += cell_time
    return total_time

def PrintBoard(board):
    for row in board:
        print("".join(row)) 


def main():
    parser = argparse.ArgumentParser(
        description="Estimate the print time for a pipe layout."
    )
    parser.add_argument("filename", help="Input file containing the pipe layout")
    args = parser.parse_args()

    board = ProcessInputfile(args.filename)
    PrintBoard(board)

    # board = FixBoard(board)
    board = FixBoardSingleCircuit(board)
    print("Fixed Board:")
    PrintBoard(board)
    print_estimate = CountPrintTimes(board)
    print(print_estimate)


if __name__ == "__main__":
    main()
