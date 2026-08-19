from mazegen import Maze


def main() -> None:
    width, height = 17, 15
    entry_pos = (0, 0)
    exit_pos = (width - 1, height - 1)

    print("=== Maze generation ===")
    maze = Maze(
        width=width,
        height=height,
        entry_pos=entry_pos,
        exit_pos=exit_pos,
        seed=42,
        perfect=True,
    )
    maze.generate()

    solution_cells = maze.solve()

    if solution_cells:
        solution_coords = [(cell.x, cell.y) for cell in solution_cells]
        print(f"\n[Solution] Path found: ({len(solution_coords)} steps):")
        print(solution_coords)
    else:
        print("\n[Solution] Path not found.")

    print(f"\n[Structure] Starting cell checking {entry_pos}:")
    start_cell = maze.grid[entry_pos[1]][entry_pos[0]]
    print(f" - Position: ({start_cell.x}, {start_cell.y})")
    print(f" - Walls: {start_cell.walls}")
    print(f" - If entry: {start_cell.is_entry}")

    walls_matrix = [
        [cell.walls for cell in row]
        for row in maze.grid
    ]
    print(f" - Size of matrix: {len(walls_matrix)}\
           rows x {len(walls_matrix[0])} columns")

    print("\n=== Maze ===")
    maze.display_ascii(show_path=False)

    print("\n=== Maze with solution path ===")
    maze.display_ascii(show_path=True)


if __name__ == "__main__":
    main()
