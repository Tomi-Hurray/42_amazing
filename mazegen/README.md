# Maze Generator

A standalone Python library for generating, solving, and visualizing customizable 2D grid mazes using Randomized Depth-First Search (Recursive Backtracker) and Breadth-First Search (BFS).

---

## Installation

Install the pre-built wheel package using `pip`:

```bash
pip install maze_generator-1.0.0-py3-none-any.whl
```
---

# Quickstart

```python

from maze_generator import Maze

# 1. Initialize and generate the maze
maze = Maze(
    width=17,
    height=15,
    entry_pos=(0, 0),
    exit_pos=(16, 14),
    seed=42,
    perfect=True
)
maze.generate()

# 2. Render ASCII maze in console
maze.display_ascii(show_path=False)

# 3. Solve the maze
maze.solve()

# 4. Solve and render with the solution path
maze.display_ascii(show_path=True)
```

|Parameter| Default| Description|
|---------|--------|------------|
|width   |required|    Number of columns (min. required for pattern: 9).|
|height  |required|    Number of rows (min. required for pattern: 7).|
|entry_pos   |required|    (x, y) coordinate of the entrance.|
|exit_pos   |required|    (x, y) coordinate of the exit.|
|seed    |None|    Seed value for reproducible random generation.|
|perfect |None|    Set False to enable loop generation (Pac-Man mode).|

