import sys
from maze_building import Maze
from parse_config import load_config, ConfigError
from print_hex import write_output


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>")
        return 1

    config_path = sys.argv[1]

    try:
        cfg = load_config(config_path)
    except ConfigError as exc:
        print(f"Configuration error: {exc}")
        return 1
    try:
        maze = Maze(
            width=cfg['WIDTH'],
            height=cfg['HEIGHT'],
            entry_pos=cfg['ENTRY'],
            exit_pos=cfg['EXIT'],
            seed=cfg.get('SEED'),
            perfect=cfg.get('PERFECT')
        )
        if maze.perfect is True:

            maze.generate()
        else:
            print("PACMAN MODEEE")
            maze.generate()


    except IndexError as exc:
        print(f"Maze generation error: {exc}")
        return 1
    except RecursionError:
        print(
            "Maze generation error: the maze is too large for the "
            "recursive backtracker (Python recursion limit reached). "
            "Try smaller WIDTH/HEIGHT values."
        )
        return 1

    print(f"Maze size: {cfg['WIDTH']} x {cfg['HEIGHT']}")
    maze.display_ascii()

    try:
        write_output(maze, cfg['OUTPUT_FILE'])
    except OSError as exc:
        print(f"Could not write output file: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
