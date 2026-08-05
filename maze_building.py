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
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.visited = False
        self.walls = {'N': True, 'S': True, 'W': True, 'E': True}
        self.is_entry = False
        self.is_exit = False
        self.is_number_block = False

class Maze:
    def __init__(self, width, height, entry_pos, exit_pos, seed=None):
        self.width = width      # max x (colums)
        self.height = height    # max y (rows)
        self.entry_pos = entry_pos  # (x, y)
        self.exit_pos = exit_pos    # (x, y)
        self.seed = seed
        self.grid = [[Cell(x=c, y=r) for c in range(width)]
                     for r in range(height)]
    def _embed_number_42(self):
        pattern_h = len(NUMBER_PATTERN)
        pattern_w = len(NUMBER_PATTERN[0])

        # Sprawdzamy czy labirynt pomieści napis (min. 1 komórka marginesu z każdej strony)
        if self.width < pattern_w + 2 or self.height < pattern_h + 2:
            print(f"[OSTRZEŻENIE] Labirynt ({self.width}x{self.height}) jest za mały dla napisu '42' "
                  f"(wymagany min. {pattern_w + 2}x{pattern_h + 2}). Napis pominięty.")
            return False

        # Środkowanie napisu
        start_x = (self.width - pattern_w) // 2
        start_y = (self.height - pattern_h) // 2

        for py, row_str in enumerate(NUMBER_PATTERN):
            for px, char in enumerate(row_str):
                if char == '#':
                    gx = start_x + px
                    gy = start_y + py
                    cell = self.grid[gy][gx]
                    cell.is_number_block = True
                    cell.visited = True  # Generator go nie odwiedzi (nie wyburzy ścian)
        return True

    def _get_unvisited_neighbors(self, cell):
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

    def generate(self):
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
                
                # 1. Ściana Północna (standardowa siatka)
                top_row += "+---" if cell.walls['N'] else "+   "
                
                # 2. Zawartość środka komórki
                if cell.is_number_block:
                    content = "#"
                elif cell.is_entry:
                    content = "E"
                elif cell.is_exit:
                    content = "X"
                else:
                    content = " "
                    
                # 3. Ściana Zachodnia + zawartość z odstepami
                mid_row += f"| {content} " if cell.walls['W'] else f"  {content} "

            # Wykończenie prawej strony wiersza
            top_row += "+\n"
            last_cell = self.grid[y][self.width - 1]
            mid_row += "|\n" if last_cell.walls['E'] else " \n"
            
            output += top_row + mid_row

        # Dolna krawędź całego labiryntu
        bottom_row = ""
        for x in range(self.width):
            cell = self.grid[self.height - 1][x]
            bottom_row += "+---" if cell.walls['S'] else "+   "
        bottom_row += "+\n"
        
        output += bottom_row
        print(output)
