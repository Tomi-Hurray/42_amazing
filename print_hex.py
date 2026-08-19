from maze_building import DIRECTIONS

WALL_BITS = {'N': 1, 'E': 2, 'S': 4, 'W': 8}

DELTA_TO_LETTER = {}
for letter, (dy, dx, _) in DIRECTIONS.items():
    DELTA_TO_LETTER[(dy, dx)] = letter


def hex_grid(maze):
    """Encode the maze's wall layout as a grid of hex digit per cell"""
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


def shortest_path(maze):
    """Return the maze's solution as a string of direction letters ('NESW')"""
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


def write_output(maze, filename):
    """Function responsible for writing the hexadecimal output to outputfile"""
    with open(filename, 'w', encoding='utf-8') as f:
        for line in hex_grid(maze):
            f.write(line + "\n")
        f.write("\n")
        f.write(f"{maze.entry_pos[0]},{maze.entry_pos[1]}\n")
        f.write(f"{maze.exit_pos[0]},{maze.exit_pos[1]}\n")
        f.write(shortest_path(maze) + "\n")
