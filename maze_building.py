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

    def __init__(self, x, y):
        self.x = x
        self.y = y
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

    def __init__(self, width, height, entry_pos,
                 exit_pos, seed=None, perfect=None):
        self.width = width      # max x (colums)
        self.height = height    # max y (rows)
        self.entry_pos = entry_pos  # (x, y)
        self.exit_pos = exit_pos    # (x, y)
        self.seed = seed
        self.perfect = perfect
        self.grid = [[Cell(x=c, y=r) for c in range(width)]
                     for r in range(height)]

    def _embed_number_42(self) -> bool:
        """Function for embbeding 42 pattern in the center."""
        pattern_h = len(NUMBER_PATTERN)
        pattern_w = len(NUMBER_PATTERN[0])

        # Checks if maze can display the 42 pattern
        if self.width < pattern_w + 2 or self.height < pattern_h + 2:
            print(f"[WARNING] Maze: ({self.width}x{self.height}) is too small \
                  for '42' pattern"
                  f"(Required min. {pattern_w + 2}x{pattern_h + 2}). Pattern \
                  omitted.")
            return False

        # Centering the 42 pattern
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
    # Generator won't visit it,thus won't remove the walls
        return True

    def _get_unvisited_neighbors(self, cell) -> list:
        """Function for getting unvisted neighbors.

        Filters out neighbors that lie outside the maze bounderies,
        have already been visited or are reserved as a part of
        '42' pattern block.
        """
        neighbors = []
        for direction, (dr, dc, opposite) in DIRECTIONS.items():
            ny = cell.y + dr  # Zmiana y (wiersza)
            nx = cell.x + dc  # Zmiana x (kolumny)
            # Checking the edges of the grid:
            if 0 <= nx < self.width and 0 <= ny < self.height:
                neighbor = self.grid[ny][nx]
                if not neighbor.visited and not neighbor.is_number_block:
                    neighbors.append((direction, neighbor, opposite))
        return neighbors

    def generate(self) -> None:
        """Main function for generating the maze."""
        if self.seed is not None:
            random.seed(self.seed)

        start_x, start_y = self.entry_pos
        # 1. pattern in the middle
        self._embed_number_42()

        # 2. setting the entry and exit points
        self._set_configured_entry_and_exit()

        start_x, start_y = self.entry_pos
        start_cell = self.grid[start_y][start_x]
        # Validation of entry point
        if start_cell.is_number_block:
            raise ValueError("Entry point is colliding with 42 pattern!")

        self._carve_passages_from(start_cell)
        if self.perfect is False:
            self.pac_man()
        start_cell = self.grid[start_y][start_x]
        # self._carve_passages_from(start_cell)
        self._set_configured_entry_and_exit()

    def pac_man(self) -> None:
        """Function that transforms perfect maze into a playable pac-man
        like experience.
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

    def solve(self) -> list | None:
        """Function for solving the maze.

        If there is a viable path, it will return it.
        """
        start_cell = self.grid[self.entry_pos[1]][self.entry_pos[0]]
        goal_cell = self.grid[self.exit_pos[1]][self.exit_pos[0]]

        queue = [start_cell]
        came_from = {start_cell: None}
        head = 0
    # index-based pointer instead of popleft(), avoids O(n) shifting
        while head < len(queue):
            current = queue[head]
            head += 1

            if current is goal_cell:
                break

            for direction, (dr, dc, opposite) in DIRECTIONS.items():
                if current.walls[direction]:
                    continue  # wall blocks passage
                nx, ny = current.x + dc, current.y + dr
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    neighbor = self.grid[ny][nx]
                    if neighbor not in came_from:
                        came_from[neighbor] = current
                        queue.append(neighbor)

        if goal_cell not in came_from:
            return None  # no path found

        # reconstruct path backwards
        path = []
        cell = goal_cell
        while cell is not None:
            path.append(cell)
            cell = came_from[cell]
        path.reverse()
        return path

    def _carve_passages_from(self, current_cell) -> None:
        """Recursively carves passages through the maze using Randomized DFS.

        Implements the recursive backtracker. Marks the current cell as
        visited, repeatedly chooses a random unvisited neighbor, removes the
        walls between them, and moves into the neighboring cell until all
        reachable neighbors have been visited.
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

    def display_ascii(self, show_path=False,
                      style: dict | None = None) -> None:
        """Main function responsible for visual representation of the maze."""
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

        for y in range(self.height):
            top_row = ""
            mid_row = ""

            for x in range(self.width):
                cell = self.grid[y][x]

                # 1. North side and standard grid
                top_row += f"{c}{hw}" if cell.walls['N'] else f"{c}{ho}"

                # 2. Content of the number block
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

                # 3. West wall + content with spacing
                mid_row += f"{vw} {content} " if \
                    cell.walls['W'] else f"  {content} "

            # Right side of the row
            top_row += f"{c}\n"
            last_cell = self.grid[y][self.width - 1]
            mid_row += f"{vw}\n" if last_cell.walls['E'] else " \n"

            output += top_row + mid_row

        # Bottom edge of the maze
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
