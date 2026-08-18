import random
from maze_building import Maze
from print_hex import write_output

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


def clear_screen() -> None:
    """Clears the terminal."""
    print('\033[H\033[J', end='')


def create_maze(cfg: dict, randomize_seed: bool = False) -> Maze:
    """Creates and generates maze."""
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


def run_interactive(maze: Maze, cfg: dict) -> None:
    """Main loop of the programme."""
    show_path = False
    current_style = '1'

    while True:
        clear_screen()
        print(f"=== Size: {cfg['WIDTH']} x {cfg['HEIGHT']} ===")
        print(
            f"Style: {STYLES[current_style]['name']} | "
            f"Path: {'ON' if show_path else 'OFF'} | "
            f"MODE: {'PERFECT' if maze.perfect else 'PACMAN MODEEE'}\n"
        )

        maze.display_ascii(show_path=show_path, style=STYLES[current_style])

        print("-" * 50)
        print("[R] Regenerate")
        print(f"[P] {'Hide' if show_path else 'Show'} path")
        print("[S] Change style")
        print("[E] Exit")
        print("-" * 50)

        choice = input("Menu: ").strip().upper()

        if choice == 'R':
            maze = create_maze(cfg, randomize_seed=True)
            if 'OUTPUT_FILE' in cfg:
                try:
                    write_output(maze, cfg['OUTPUT_FILE'])
                except OSError:
                    pass

        elif choice == 'P':
            show_path = not show_path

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
