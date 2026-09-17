import random
from maze_building import Maze
from maze_building import COLORS
from print_hex import write_output
from typing import TypedDict

STYLES = {
    '1': {
        'name': 'Classic (+, -, |)',
        'corner': '+',
        'h_wall': '---',
        'h_open': '   ',
        'v_wall': '|',
        'path': '°',
        'block': '#',
    },
    '2': {
        'name': 'Hashes and blocks (#)',
        'corner': '#',
        'h_wall': '###',
        'h_open': '   ',
        'v_wall': '#',
        'path': '*',
        'block': '█',
    },
    '3': {
        'name': 'Unicode',
        'corner': '┼',
        'h_wall': '───',
        'h_open': '   ',
        'v_wall': '│',
        'path': '·',
        'block': '▓',
    },
}


class MazeConfig(TypedDict):
    """Configuration values used to generate and export a maze.

    Attributes:
        WIDTH: Width of the maze in cells.
        HEIGHT: Height of the maze in cells.
        ENTRY: (x, y) coordinates of the maze entry point.
        EXIT: (x, y) coordinates of the maze exit point.
        SEED: Random seed used for maze generation.
        OUTPUT_FILE: Path of the file where the maze is exported.
        PERFECT: Whether to generate a perfect maze without additional
            Pac-Man-style passages.
    """
    WIDTH: int
    HEIGHT: int
    ENTRY: tuple[int, int]
    EXIT: tuple[int, int]
    SEED: int
    OUTPUT_FILE: str
    PERFECT: bool


def clear_screen() -> None:
    """Clears the terminal."""
    print('\033[H\033[J', end='')


def create_maze(cfg: MazeConfig, randomize_seed: bool = False) -> Maze:
    """Create and generate a maze from the supplied configuration.

    Uses the configured random seed unless random seed generation is
    requested.

    Args:
        cfg: Maze configuration containing dimensions, entry and exit
            positions, seed, and generation settings.
        randomize_seed: Whether to generate a new random seed instead
            of using the configured seed. Defaults to False.

    Returns:
        Maze: A generated maze configured according to ``cfg``.
    """
    seed_val = random.randint(1, 999999) if randomize_seed else cfg.get('SEED')

    maze = Maze(
        width=cfg['WIDTH'],
        height=cfg['HEIGHT'],
        entry_pos=cfg['ENTRY'],
        exit_pos=cfg['EXIT'],
        seed=seed_val,
        perfect=cfg.get('PERFECT', True),
        )
    maze.generate()
    return maze


def run_interactive(maze: Maze, cfg: MazeConfig) -> None:
    """Run the interactive maze menu.

    Displays the maze and provides options to regenerate the maze,
    show or hide the solution path, change the display style or color,
    and exit the program.

    Args:
        maze: The maze to display and interact with.
        cfg: Maze configuration used when regenerating the maze and
            displaying its dimensions.
    """
    show_path = False
    current_style = '1'
    current_color = '1'

    while True:
        print(f"=== Size: {cfg['WIDTH']} x {cfg['HEIGHT']} ===")
        print(
            f"Style: {STYLES[current_style]['name']} | "
            f"Color: {COLORS[current_color][0]} | "
            f"Path: {'ON' if show_path else 'OFF'} | "
            f"MODE: {'PERFECT' if maze.perfect else 'PACMAN MODEEE'}\n"
        )

        maze.display_ascii(show_path=show_path, style=STYLES[current_style],
                           color_code=COLORS[current_color][1],)

        print("-" * 50)
        print("[R] Regenerate")
        print(f"[P] {'Hide' if show_path else 'Show'} path")
        print("[S] Change style")
        print("[C] Change maze color")
        print("[E] Exit")
        print("-" * 50)

        choice = input("Menu: ").strip().upper()

        if choice == 'R':
            clear_screen()
            maze = create_maze(cfg, randomize_seed=True)
            if 'OUTPUT_FILE' in cfg:
                try:
                    write_output(maze, cfg['OUTPUT_FILE'])
                except OSError:
                    pass

        elif choice == 'P':
            show_path = not show_path

        elif choice == 'C':
            clear_screen()
            print("Colors:")
            for k,  v in COLORS.items():
                name = v[0]
                print(f"[{k}] {name}")
            choice_color = input("choose color (1-3): ").strip()
            if choice_color in COLORS:
                current_color = choice_color
        elif choice == 'S':
            clear_screen()
            print("Styles:")
            for key, val in STYLES.items():
                print(f"[{key}] {val['name']}")
            choice_style = input("Choose style (1-3): ").strip()
            if choice_style in STYLES:
                current_style = choice_style

        elif choice == 'E':
            print("Shutting down...")
            break
