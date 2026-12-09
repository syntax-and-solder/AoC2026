import argparse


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

    board = FixBoard(board)
    print("Fixed Board:")
    PrintBoard(board)
    print_estimate = CountPrintTimes(board)
    print(print_estimate)


if __name__ == "__main__":
    main()
