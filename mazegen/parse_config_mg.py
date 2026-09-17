from typing import Any, cast
from interactive_mg import MazeConfig


class ConfigError(Exception):
    pass


REQUIRED_KEYS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")
POINT_KEYS = ("ENTRY", "EXIT")
BOOL_KEYS = ("PERFECT",)
INT_KEYS = ("WIDTH", "HEIGHT", "SEED")
VALID_KEYS = set(REQUIRED_KEYS) | {"SEED"}


def parse_point(val_str: str, name: str) -> tuple[int, int]:
    """Parse 'x,y' string into an (x, y) tuple of ints

    Args:
        val_str: coordinate string in forat "x,y" from config.txt
        name: Configuration key name used in error messages

    Returns:
        tuple[int, int]: Parsed x and y coordinates

    Raises:
        ConfigeError: If the value doe not contain exactly two
        coordinates or either coordinate is not an int
    """
    parts = val_str.split(',')
    if len(parts) != 2:
        raise ConfigError(f"{name}: expected format 'x,y', got '{val_str}'.")

    x_str, y_str = parts[0].strip(), parts[1].strip()
    try:
        return int(x_str), int(y_str)
    except ValueError as exc:
        raise ConfigError(
            f"{name}: coordinates must be integers, got '{val_str}'."
        ) from exc


def parse_bool(val_str: str, name: str) -> bool:
    """Parse all false and true strings into a bool

    Args:
        val_str: string in bool format from config.txt
        name: Configuration key name used in error messages

    Returns:
        bool: True for an accepted true value, or False for
        false value

    Raises:
        ConfigError: If the value is not a recognized bool
    """
    normalized = val_str.strip().lower()
    if normalized in ("true", "1", "yes", "on"):
        return True
    if normalized in ("false", "0", "no", "off"):
        return False
    raise ConfigError(f"{name}: expected a boolean value, got '{val_str}'.")


def validate_point(
    point: tuple[int, int], width: int, height: int, name: str
) -> None:
    """Validate that a point lies within the maze boundaries.

    Args:
        point: The (x, y) coordinates to validate.
        width: Width of the maze.
        height: Height of the maze.
        name: Configuration key name used in error messages.

    Raises:
        ConfigError: If the point's x or y coordinate is outside
            the maze boundaries.
    """
    x, y = point
    if not (0 <= x < width):
        raise ConfigError(f"{name}: x={x} is outside"
                          f"the maze (0-{width - 1}).")
    if not (0 <= y < height):
        raise ConfigError(f"{name}: y={y} is outside"
                          f"the maze (0-{height - 1}).")


def validate_entry_exit(
    entry: tuple[int, int], exit_: tuple[int, int], width: int, height: int
) -> None:
    """Validate that the entry and exit points are within maze bounds.

    Also ensures that the entry and exit points are not the same cell.

    Args:
        entry: The (x, y) coordinates of the maze entry.
        exit_: The (x, y) coordinates of the maze exit.
        width: Width of the maze.
        height: Height of the maze.

    Raises:
        ConfigError: If either point is outside the maze boundaries or
            if the entry and exit points are identical."""
    validate_point(entry, width, height, "ENTRY")
    validate_point(exit_, width, height, "EXIT")
    if entry == exit_:
        raise ConfigError("ENTRY and EXIT cannot be identical.")


def load_config(filename: str = "config.txt") -> MazeConfig:
    """Load and validate maze configuration from a file.

    Reads a KEY=VALUE configuration file, parses values according to
    their expected types, checks required keys, and validates maze
    dimensions and entry/exit points.

    Args:
        filename: Path to the configuration file.
            Defaults to ``"config.txt"``.

    Returns:
        MazeConfig: The validated maze configuration.

    Raises:
        ConfigError: If the configuration file cannot be read, contains
            invalid values, is missing required keys, or contains
            invalid maze dimensions or entry/exit points.
    """
    config: dict[str, Any] = {}

    try:
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except FileNotFoundError as exc:
        raise ConfigError(f"Configuration file not found: \
                          '{filename}'.") from exc
    except OSError as exc:
        raise ConfigError(f"Could not read '{filename}': {exc}.") from exc

    for line_no, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line or line.startswith('#'):
            continue
        if '=' not in line:
            raise ConfigError(f"Line {line_no}: expected 'KEY=VALUE',\
                               got '{line}'.")
        key, val = line.split('=', 1)
        key, val = key.strip().upper(), val.strip()
        if key not in VALID_KEYS:
            raise ConfigError(
                f"Line {line_no}: unknown configuration key '{key}'."
                )
        if key in config:
            raise ConfigError(
                f"Line {line_no}: duplicate configuration key '{key}'."
                )
        if not key:
            raise ConfigError(f"Line {line_no}: missing key before '='.")
        if not val:
            raise ConfigError(f"Line {line_no}: missing value for '{key}'.")

        if key in POINT_KEYS:
            config[key] = parse_point(val, key)
        elif key in BOOL_KEYS:
            config[key] = parse_bool(val, key)
        elif key in INT_KEYS:
            try:
                config[key] = int(val)
            except ValueError as exc:
                raise ConfigError(f"{key}: expected an integer,\
                                   got '{val}'.") from exc
        else:
            config[key] = val

    missing = [k for k in REQUIRED_KEYS if k not in config]
    if missing:
        raise ConfigError(f"Missing mandatory key(s): {', '.join(missing)}.")

    width, height = config["WIDTH"], config["HEIGHT"]
    if width <= 0 or height <= 0:
        raise ConfigError("WIDTH and HEIGHT must be positive integers.")

    validate_entry_exit(config["ENTRY"], config["EXIT"], width, height)

    return cast(MazeConfig, config)
