*This project has been created as part of the 42 curriculum by zuzajac, tkorytko.*

# a_maze_ing

## Description

`a_maze_ing` is a Python program that generates, solves, and displays customizable 2D grid mazes.

The project reads a plain-text configuration file describing the size of the maze, the entry and exit points, and a few generation options, then:

1. Generates a maze on a `width x height` grid, always embedding a decorative "42" block pattern in the center.
2. Solves the maze, finding the shortest path from entry to exit.
3. Writes a compact, machine-readable representation of the maze (walls, entry/exit coordinates, and solution path) to an output file, encoded in hexadecimal.
4. Displays the maze in the terminal through an interactive ASCII menu, letting the user regenerate the maze, toggle the solution path, and switch between several visual styles.

The core maze logic (`maze_building.py`) is written as a standalone, reusable module with no dependency on the interactive/CLI part of the project, so it can be imported and used independently in other Python programs.

## Instructions

### Requirements

- Python 3.10+ (uses `tuple[int, int]` / `X | Y` type hints and the `dict | None` syntax)
- No third-party dependencies for the core program

### Compilation / running via Makefile

```bash
make run          # runs a_maze_ing.py using config.txt
make debug        # runs the program under pdb
make lint         # runs flake8 + mypy (relaxed)
make lint-strict  # runs flake8 + mypy --strict
make clean        # removes caches/bytecode
make fclean       # clean + removes output.txt
make re           # fclean + all
```

By default `make run` executes:

```bash
python3 a_maze_ing.py config.txt
```

You can also run it manually against any config file:

```bash
python3 a_maze_ing.py path/to/your_config.txt
```

### Using the reusable module standalone

The maze engine can also be installed and used on its own, outside of the CLI/interactive tool:

```bash
pip install maze_generator-1.0.0-py3-none-any.whl
```

```python
from maze_generator import Maze

maze = Maze(
    width=17,
    height=15,
    entry_pos=(0, 0),
    exit_pos=(16, 14),
    seed=42,
    perfect=True,
)
maze.generate()
maze.display_ascii(show_path=False)
maze.solve()
maze.display_ascii(show_path=True)
```

| Parameter  | Default  | Description                                              |
|------------|----------|------------------------------------------------------------|
| width      | required | Number of columns (min. required for the "42" pattern: 9). |
| height     | required | Number of rows (min. required for the "42" pattern: 7).    |
| entry_pos  | required | `(x, y)` coordinate of the entrance.                       |
| exit_pos   | required | `(x, y)` coordinate of the exit.                           |
| seed       | `None`   | Seed value for reproducible random generation.              |
| perfect    | `None`   | Set to `False` to enable loop generation ("Pac-Man" mode).  |

### Interactive controls

Once the maze is generated, the program drops into an interactive menu:

- `R` — regenerate the maze with a new random seed
- `P` — toggle showing the solved path
- `S` — change the display style (Classic / Hashes / Unicode)
- `E` — exit the program

## Configuration file format

The config file uses a plain-text `KEY=VALUE` format, one setting per line. Blank lines and lines starting with `#` are ignored as comments. Keys are case-insensitive.

```
WIDTH=17
HEIGHT=15
ENTRY=0,0
EXIT=16,14
OUTPUT_FILE=output.txt
PERFECT=true
SEED=42
```

| Key           | Type              | Required | Description                                             |
|---------------|-------------------|----------|-----------------------------------------------------------|
| `WIDTH`       | positive integer  | yes      | Number of columns in the maze grid.                       |
| `HEIGHT`      | positive integer  | yes      | Number of rows in the maze grid.                           |
| `ENTRY`       | `x,y` point       | yes      | Entry coordinates, must be inside the grid.                |
| `EXIT`        | `x,y` point       | yes      | Exit coordinates, must be inside the grid and differ from `ENTRY`. |
| `OUTPUT_FILE` | string            | yes      | Path of the file the hex-encoded maze/solution is written to. |
| `PERFECT`     | boolean           | yes      | `true`/`yes`/`on`/`1` for a perfect maze (single unique path); `false`/`no`/`off`/`0` enables extra loops ("Pac-Man" mode). |
| `SEED`        | integer           | no       | Seed for deterministic maze generation. Omit for a random maze. |

Boolean values accept `true/false`, `1/0`, `yes/no`, and `on/off` (case-insensitive). Any parsing or validation failure (missing keys, out-of-bounds points, non-integer dimensions, identical entry/exit, etc.) raises a `ConfigError` with a descriptive message and stops the program before any maze is generated.

## Maze generation algorithm

The maze is generated using **Randomized Depth-First Search**, also known as the **Recursive Backtracker**:

1. Start from the entry cell and mark it as visited.
2. Look at all unvisited neighbors of the current cell.
3. If there is at least one, pick one at random, knock down the wall between the current cell and that neighbor, move into it, and recurse.
4. If there are none, backtrack (return from the recursive call) to the previous cell and repeat.
5. The process ends once every reachable cell has been visited.

When `PERFECT=false`, a second pass (`pac_man`) runs over the finished maze and, for every cell that still has exactly one open side (a dead end with 3 standing walls), randomly knocks down one more wall toward a valid neighbor. This introduces loops and turns the strict "perfect maze" (a spanning tree with exactly one path between any two cells) into a maze with cycles and multiple possible routes, similar to a Pac-Man-style level.

The maze is solved with a **Breadth-First Search (BFS)** from the entry to the exit cell, which guarantees the shortest path in terms of number of steps, since every move between adjacent cells has the same cost.

### Why this algorithm

- The recursive backtracker is simple to implement, produces long, winding corridors with few short dead ends, and tends to generate visually interesting mazes compared to alternatives like Kruskal's or Prim's algorithm, which produce more uniformly branching mazes.
- It naturally produces a "perfect maze" (a spanning tree over the grid), which is exactly the property needed before optionally relaxing it into a loopy maze for the `PERFECT=false` mode.
- BFS was chosen for solving because the maze is unweighted (every edge/move costs the same), so BFS is the simplest algorithm that guarantees an optimal (shortest) solution, without the overhead of a priority queue as required by Dijkstra's algorithm.

## Reusable module

`maze_building.py` is designed to be usable independently of the rest of the project (the config parser, the hex-output writer, and the interactive CLI):

- It has **no imports** from any other project file and no dependency on `stdin`/`stdout` beyond optional `print()` warnings and the ASCII display function.
- It exposes two classes, `Cell` and `Maze`, and only depends on Python's standard library (`random`).
- `Maze` can be instantiated and used purely programmatically (`generate()`, `solve()`, `pac_man()`, `display_ascii()`) by any other Python project, without needing a config file or the interactive menu.
- It is packaged and distributable on its own as the `maze_generator` wheel shown in the Instructions section, so other programs can `pip install` and `import maze_generator` directly.

The rest of the project (`parse_config.py`, `print_hex.py`, `interactive.py`, `a_maze_ing.py`) builds a specific CLI/interactive experience on top of this reusable core, but is not itself part of the reusable library.

## Resources

- Wikipedia — [Maze generation algorithm](https://en.wikipedia.org/wiki/Maze_generation_algorithm) for an overview of common generation approaches.
- Wikipedia — [Breadth-first search](https://en.wikipedia.org/wiki/Breadth-first_search) for the shortest-path solving algorithm.
- Python official documentation for the `random`, `typing`, and `argparse`-adjacent standard library modules used throughout the project.

### AI usage

An AI assistant was used during this project for:

- Explaining concepts back to the team during development (e.g. hex-encoding of wall bitmasks, BFS path reconstruction, KEY=VALUE config parsing)
- Drafting and structuring this README.md file based on the project's actual code and the 42 documentation requirements.

All generation and solving logic, the config parser, and the interactive CLI were designed and implemented by the team; AI assistance was limited to documentation, explanation, and structuring support.

## Team and project management

### Roles

- **[tkorytko]** — generating the maze, mazgen, interactive game modes, LICENSE
- **[zuzajac]** — the hex output, finding shortest path (BFS), edge cases, parsing

### Planning

- [1 meeting : algorithm research and core `Maze`/`Cell` classes; 2nd meeting : config parsing and hex output format; 3rd meeting: interactive CLI and display styles; 4th meeting: testing, linting, and documentation.]

### What worked well / what could be improved

- **Worked well:** [e.g. splitting the core algorithm from the CLI early made the module genuinely reusable; using a shared `DIRECTIONS` dict kept generation, solving, and display logic consistent.]
- **Could be improved:** [e.g. the recursive backtracker hits Python's recursion limit on very large mazes; an iterative version would remove that constraint.]

### Tools used

- `flake8` and `mypy` for linting and static type checking (see `make lint` / `make lint-strict`).
- `make` for build/run/lint/clean automation.
- Git for version control.

## Features

- **Perfect vs. "Pac-Man" mode** — `PERFECT=true` produces a strict perfect maze (exactly one path between any two cells); `PERFECT=false` adds extra loops by opening one additional wall on every dead end, producing a more game-like maze with multiple valid routes.
- **Embedded "42" pattern** — every maze embeds the number 42 as a block of unreachable, pre-visited cells in its center (skipped automatically with a warning if the maze is too small to fit it).
- **Multiple display styles** — the interactive menu supports switching between three ASCII rendering styles (Classic `+`/`-`/`|`, Hashes `#`, and Unicode box-drawing characters) without regenerating the maze.
- **Hexadecimal maze export** — `print_hex.py` encodes each cell's walls (N/E/S/W) as a single hex digit (bitmask `N=1, E=2, S=4, W=8`), producing a compact grid representation plus entry/exit coordinates and the shortest-path solution, written to the configured `OUTPUT_FILE`.
- **Robust error handling** — configuration errors, invalid maze geometry, and recursion-depth issues on very large mazes are all caught with clear, specific error messages instead of raw tracebacks.