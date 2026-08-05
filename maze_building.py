import random

DIRECTIONS = {
    'N': (-1, 0, 'S'),
    'S': (1, 0, 'N'),
    'W': (0, -1, 'E'),
    'E': (0, 1, 'W')
}


class Cell:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.visited = False
        self.walls = {'N': True, 'S': True, 'W': True, 'E': True}
        self.is_entry = False
        self.is_exit = False


class Maze:
    def __init__(self, width, height, entry_pos, exit_pos, seed=None):
        self.width = width      # max x (colums)
        self.height = height    # max y (rows)
        self.entry_pos = entry_pos  # (x, y)
        self.exit_pos = exit_pos    # (x, y)
        self.seed = seed
        self.grid = [[Cell(x=c, y=r) for c in range(width)]
                     for r in range(height)]

    def _get_unvisited_neighbors(self, cell):
        neighbors = []
        for direction, (dr, dc, opposite) in DIRECTIONS.items():
            ny = cell.y + dr  # Zmiana y (wiersza)
            nx = cell.x + dc  # Zmiana x (kolumny)
            # Checking the edges of the grid:
            if 0 <= nx < self.width and 0 <= ny < self.height:
                neighbor = self.grid[ny][nx]
                if not neighbor.visited:
                    neighbors.append((direction, neighbor, opposite))
        return neighbors

    def generate(self):
        if self.seed is not None:
            random.seed(self.seed)

        start_x, start_y = self.entry_pos

        # Validation of entry point
        if not (0 <= start_x < self.width and 0 <= start_y < self.height):
            raise IndexError(
                f"ENTRY point={self.entry_pos} is out of bounds!"
            )

        start_cell = self.grid[start_y][start_x]
        self._carve_passages_from(start_cell)
        self._set_configured_entry_and_exit()

    def _carve_passages_from(self, current_cell):
        current_cell.visited = True
        while True:
            neighbors = self._get_unvisited_neighbors(current_cell)
            if not neighbors:
                break
            direction, next_cell, opposite = random.choice(neighbors)
            current_cell.walls[direction] = False
            next_cell.walls[opposite] = False
            self._carve_passages_from(next_cell)

    def _set_configured_entry_and_exit(self):
        ex, ey = self.entry_pos
        xx, xy = self.exit_pos

        self.grid[ey][ex].is_entry = True
        self.grid[xy][xx].is_exit = True

    def display_ascii(self):
        output = ""
        for y in range(self.height):
            top_row = ""
            mid_row = ""
            for x in range(self.width):
                cell = self.grid[y][x]
                # 1. Ściana Północna (N)
                top_row += "+---" if cell.walls['N'] else "+   "
                # 2. Zawartość środka
                if cell.is_entry:
                    content = "E"
                elif cell.is_exit:
                    content = "X"
                else:
                    content = " "
                # 3. Ściana Zachodnia (W) + zawartość (2 spacje wokół znaku)
                mid_row += f"| {content} " if cell.walls['W'] \
                    else f"  {content} "

            # Zamykamy wiersz z prawej strony (ściana E ostatniej komórki)
            top_row += "+\n"
            last_cell = self.grid[y][self.width - 1]
            mid_row += "|\n" if last_cell.walls['E'] else " \n"
            output += top_row + mid_row

        # Dolna krawędź całego labiryntu (ściana S ostatniego wiersza)
        bottom_row = ""
        for x in range(self.width):
            cell = self.grid[self.height - 1][x]
            bottom_row += "+---" if cell.walls['S'] else "+   "
        bottom_row += "+\n"
        output += bottom_row
        print(output)
        print(content)
