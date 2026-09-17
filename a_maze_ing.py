import sys
from parse_config import load_config, ConfigError
from print_hex import write_output
from interactive import run_interactive, create_maze

STYLES = {
    '1': {
        'name': 'Classic (+, -, |)',
        'corner': '+',
        'h_wall': '---',
        'h_open': '   ',
        'v_wall': '|',
        'path': '.',
        'block': '#',
    },
    '2': {
        'name': 'Hashes (#)',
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
    """Clears the terminal"""
    print('\033[H\033[J', end='')


def main() -> int:
    """This is the main function of the whole programme.

    It covers error handling, that is:
    ConfigError, IndexError and RecursionError, OSError
    and calls 'run_interactive' function that handles the main loop.
    """
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>")
        return 1

    config_path = sys.argv[1]

    try:
        cfg = load_config(config_path)
        maze = create_maze(cfg, randomize_seed=False)
        run_interactive(maze, cfg)
    except ConfigError as exc:
        print(f"Configuration error: {exc}")
        return 1
    except IndexError as exc:
        print(f"Maze generation error: {exc}")
        return 1
    except ValueError as exc:
        print(f"Maze generation error: {exc}")
        return 1

    except RecursionError:
        print(
            "Maze generation error: the maze is too large for the "
            "recursive backtracker (Python recursion limit reached). "
            "Try smaller WIDTH/HEIGHT values."
        )
        return 1
    except KeyboardInterrupt:
        print("\nNo i co ty klikknales")
        return 0

    try:
        write_output(maze, cfg['OUTPUT_FILE'])
    except OSError as exc:
        print(f"Could not write output file: {exc}")
        return 1
    clear_screen()
    return 0


if __name__ == '__main__':
    sys.exit(main())
