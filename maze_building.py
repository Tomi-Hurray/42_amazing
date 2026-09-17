import random

DIRECTIONS = {
    'N': (-1, 0, 'S'),
    'S': (1, 0, 'N'),
    'W': (0, -1, 'E'),
    'E': (0, 1, 'W')
}

NUMBER_PATTERN = [
    "#   ###",
    "#     #",
    "### ###",
    "  # #  ",
    "  # ###"
]

COLORS = {
    '1': ('White', '\033[97m'),
    '2': ('Red', '\033[91m'),
    '3': ('Yellow', '\033[93m')
}

RESET = '\033[0m'


class Cell:
    """A class representing singular cell in the maze grid.

    Attributes:
        x, y: coordinates.
        visited: if the cell was already visited or not.
        walls: walls of the cell, if they're open or closed.
        is_entry: if the cell is an entry point.
        is_exit: if the cell is an exit point.
        is_number_block: if is a part of '42' pattern in the center.
        is_editable: whether or not can be edited (Walls opened).
    """

    def __init__(self, x: int, y: int) -> None:
        self.x: int = x
        self.y: int = y
        self.visited = False
        self.walls = {'N': True, 'S': True, 'W': True, 'E': True}
        self.is_entry = False
        self.is_exit = False
        self.is_number_block = False
        self.is_editable = True


class Maze:
    """A class representing the whole maze.

    Attributes:
        width, height: dimensions of the maze.
        entry_pos: position of the entry point.
        exit_pos: position of the exit point.
        seed: value used for deterministic random generation.
        perfect: decides if it is a perfect maze or not.
        grid: list storing Cell objects representing the maze.
    """

    def __init__(self, width: int, height: int, entry_pos: tuple[int, int],
                 exit_pos: tuple[int, int], seed: int | None = None,
                 perfect: bool | None = None) -> None:
        self.width = width
        self.height = height
        self.entry_pos = entry_pos
        self.exit_pos = exit_pos
        self.seed = seed
        self.perfect = perfect
        self.grid = [[Cell(x=c, y=r) for c in range(width)]
                     for r in range(height)]

    def _embed_number_42(self) -> bool:
        """Embbeding 42 pattern in the center.

        The pattern is omitted if the maze is too small to contain it with
        two cells margin.

        Returns:
            bool: True if the 42 patern was sucessfuly embeded
                    otherwise False if maze is too small
        """
        pattern_h = len(NUMBER_PATTERN)
        pattern_w = len(NUMBER_PATTERN[0])

        if self.width < pattern_w + 2 or self.height < pattern_h + 2:
            print(f"[WARNING] Maze: ({self.width}x{self.height}) is too small"
                  f"for '42' pattern"
                  f"(Required min. {pattern_w + 2}x{pattern_h + 2}). Pattern"
                  f" omitted.")
            return False

        start_x = (self.width - pattern_w) // 2
        start_y = (self.height - pattern_h) // 2

        for py, row_str in enumerate(NUMBER_PATTERN):
            for px, char in enumerate(row_str):
                if char == '#':
                    gx = start_x + px
                    gy = start_y + py
                    cell = self.grid[gy][gx]
                    cell.is_number_block = True
                    cell.visited = True

        return True

    def _get_unvisited_neighbors(self, cell: Cell
                                 ) -> list[tuple[str, Cell, str]]:
        """Get valid unvisted neighboring cells.

        Filters out neighbors that lie outside the maze bounderies,
        have already been visited or are reserved as a part of
        '42' pattern block.

        Returns:
            list[tuple[str, Cell, str]]: A list of valid neighboring cells.
            Each tuple contains the direction to the neighbor, the
            neighboring cell, and the opposite direction.
        """
        neighbors = []
        for direction, (dr, dc, opposite) in DIRECTIONS.items():
            ny = cell.y + dr
            nx = cell.x + dc
            if 0 <= nx < self.width and 0 <= ny < self.height:
                neighbor = self.grid[ny][nx]
                if not neighbor.visited and not neighbor.is_number_block:
                    neighbors.append((direction, neighbor, opposite))
        return neighbors

    def generate(self) -> None:
        """Generate the maz and configure its entry and exit points

        Seeds the random number generator when a seed is configured, embeds
        the number 42 pattern, carves the maze passages, and optionally
        modifies the maze for Pac-Man-style gameplay.

        Raises:
            ValueError: If the configured entry point overlaps the 42 pattern.
        """
        if self.seed is not None:
            random.seed(self.seed)

        start_x, start_y = self.entry_pos
        end_x, end_y = self.exit_pos
        self._embed_number_42()

        self._set_configured_entry_and_exit()

        start_cell = self.grid[start_y][start_x]
        end_cell = self.grid[end_y][end_x]
        if start_cell.is_number_block:
            raise ValueError("Entry point is colliding with 42 pattern!")
        if end_cell.is_number_block:
            raise ValueError("Exit point is colliding with 42 pattern!")

        self._carve_passages_from(start_cell)
        if self.perfect is False:
            self.pac_man()
        start_cell = self.grid[start_y][start_x]
        self._set_configured_entry_and_exit()

    def pac_man(self) -> None:
        """Transforms perfect maze into a playable pac-man
        like experience.

        Removes random wall in three-wall cells.
        """

        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]

                if cell.is_number_block:
                    continue

                standing_walls = [d for d, is_wall in cell.walls.items()
                                  if is_wall]

                if len(standing_walls) == 3:
                    removable = []
                    for direction in standing_walls:
                        dr, dc, opposite = DIRECTIONS[direction]
                        ny, nx = y + dr, x + dc

                        if 0 <= nx < self.width and 0 <= ny < self.height:
                            neighbor = self.grid[ny][nx]
                            if not neighbor.is_number_block:
                                removable.append((direction, neighbor,
                                                  opposite))

                    if removable:
                        (direction, neighbor,
                            opposite) = random.choice(removable)
                        cell.walls[direction] = False
                        neighbor.walls[opposite] = False

    def solve(self) -> list[Cell] | None:
        """Find a path from the maze entry to exit.

        Uses breadth-first search to solve th emaze while respecting
        the walls bteen cells.

        Returns:
            list[Cell] | None: If there is a viable entry-exit path,
              it will return it, otherwise None.
        """
        start_cell = self.grid[self.entry_pos[1]][self.entry_pos[0]]
        goal_cell = self.grid[self.exit_pos[1]][self.exit_pos[0]]

        queue = [start_cell]
        came_from: dict[Cell, Cell | None] = {start_cell: None}
        head = 0
        while head < len(queue):
            current = queue[head]
            head += 1

            if current is goal_cell:
                break

            for direction, (dr, dc, opposite) in DIRECTIONS.items():
                if current.walls[direction]:
                    continue
                nx, ny = current.x + dc, current.y + dr
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    neighbor = self.grid[ny][nx]
                    if neighbor not in came_from:
                        came_from[neighbor] = current
                        queue.append(neighbor)

        if goal_cell not in came_from:
            return None

        path: list[Cell] = []
        cell: Cell | None = goal_cell
        while cell is not None:
            path.append(cell)
            cell = came_from[cell]
        path.reverse()
        return path

    def _carve_passages_from(self, current_cell: Cell) -> None:
        """Recursively carves passages through the maze using Randomized DFS.

        Implements the recursive backtracker. Marks the current cell as
        visited, repeatedly chooses a random unvisited neighbor, removes the
        walls between them, and moves into the neighboring cell until all
        reachable neighbors have been visited.

        Args:
            current_cell: The cell from which maze craving begins
        """

        current_cell.visited = True
        while True:
            neighbors = self._get_unvisited_neighbors(current_cell)
            if not neighbors:
                break
            direction, next_cell, opposite = random.choice(neighbors)
            current_cell.walls[direction] = False
            next_cell.walls[opposite] = False
            self._carve_passages_from(next_cell)

    def _set_configured_entry_and_exit(self) -> None:
        """Sets the entry and exit points."""
        ex, ey = self.entry_pos
        xx, xy = self.exit_pos

        self.grid[ey][ex].is_entry = True
        self.grid[xy][xx].is_exit = True

    def display_ascii(self, show_path: bool = False,
                      style: dict[str, str] | None = None,
                      color_code: str = '',) -> None:
        """Display an ASCII representation of the maze.

    The maze is printed to the console using the specified style.
    Optionally displays the shortest path from the entry to the exit.

    Args:
        show_path: Whether to display the solution path and its length.
            Defaults to False.
        style: Optional mapping defining the characters used to render
            maze corners, walls, open spaces, the path, and 42 blocks.
            Defaults to None, which uses the built-in ASCII characters.
    """
        path = self.solve()
        path_coords = {(c.x, c.y) for c in path} if path else set()
        output = ""

        if style is None:
            c = '+'
            hw = '---'
            ho = '   '
            vw = '|'
            p_char = '°'
            b_char = '#'
        else:
            c = style['corner']
            hw = style['h_wall']
            ho = style['h_open']
            vw = style['v_wall']
            p_char = style['path']
            b_char = style['block']

        RESET = '\033[0m' if color_code else ''
        c = f"{color_code}{c}{RESET}" if color_code else c
        hw = f"{color_code}{hw}{RESET}" if color_code else hw
        vw = f"{color_code}{vw}{RESET}" if color_code else vw

        for y in range(self.height):
            top_row = ""
            mid_row = ""

            for x in range(self.width):
                cell = self.grid[y][x]

                top_row += f"{c}{hw}" if cell.walls['N'] else f"{c}{ho}"

                if cell.is_number_block:
                    content = b_char
                elif cell.is_entry:
                    content = "E"
                elif cell.is_exit:
                    content = "X"
                elif (x, y) in path_coords:
                    if show_path is False:
                        content = ' '
                    else:
                        content = p_char
                else:
                    content = " "

                mid_row += f"{vw} {content} " if \
                    cell.walls['W'] else f"  {content} "

            top_row += f"{c}\n"
            last_cell = self.grid[y][self.width - 1]
            mid_row += f"{vw}\n" if last_cell.walls['E'] else " \n"

            output += top_row + mid_row

        bottom_row = ""
        for x in range(self.width):
            cell = self.grid[self.height - 1][x]
            bottom_row += f"{c}{hw}" if cell.walls['S'] else f"{c}{ho}"
        bottom_row += f"{c}\n"

        output += bottom_row
        print(output)

        if show_path:
            if path is None:
                print("No path found!")
            else:
                print(f"Shortest path length: {len(path) - 1} steps")
