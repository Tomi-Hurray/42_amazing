from maze_building import DIRECTIONS, Maze

WALL_BITS = {'N': 1, 'E': 2, 'S': 4, 'W': 8}

DELTA_TO_LETTER = {}
for letter, (dy, dx, _) in DIRECTIONS.items():
    DELTA_TO_LETTER[(dy, dx)] = letter


def hex_grid(maze: Maze) -> list[str]:
    """Encode the maze's wall layout as hexadecimal digits.

    Each cell is represented by a single hexadecimal digit whose bits
    indicate which walls are present.

    Args:
        maze: The maze whose wall layout should be encoded.

    Returns:
        list[str]: A list of strings representing the maze, with one
            hexadecimal digit for each cell.
    """
    lines = []
    for row in maze.grid:
        line = ""
        for cell in row:
            value = 0
            for direction, bit in WALL_BITS.items():
                if cell.walls[direction]:
                    value |= bit
            line += format(value, 'x')
        lines.append(line)
    return lines


def shortest_path(maze: Maze) -> str:
    """Return the maze solution as a sequence of direction letters.

    Each letter represents one movement from the entry toward the exit,
    using ``N`` for north, ``E`` for east, ``S`` for south, and ``W``
    for west.

    Args:
        maze: The maze to solve.

    Returns:
        str: The solution path as a sequence of direction letters,
            or an empty string if no path exists."""
    path = maze.solve()
    if not path:
        return ""

    letters = ""
    for i in range(len(path) - 1):
        current = path[i]
        next_cell = path[i + 1]
        dy = next_cell.y - current.y
        dx = next_cell.x - current.x
        letters += DELTA_TO_LETTER[(dy, dx)]

    return letters


def write_output(maze: Maze, filename: str) -> None:
    """Write the maze and its solution to an output file.

    The output contains the maze's hexadecimal wall representation,
    entry and exit coordinates, and the shortest solution path.

    Args:
        maze: The maze to write to the output file.
        filename: Path of the file where the maze output will be written.

    Raises:
        OSError: If the output file cannot be opened or written."""
    with open(filename, 'w', encoding='utf-8') as f:
        for line in hex_grid(maze):
            f.write(line + "\n")
        f.write("\n")
        f.write(f"{maze.entry_pos[0]},{maze.entry_pos[1]}\n")
        f.write(f"{maze.exit_pos[0]},{maze.exit_pos[1]}\n")
        f.write(shortest_path(maze) + "\n")
