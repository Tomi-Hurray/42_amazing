from typing import Any


class ConfigError(Exception):
    pass


REQUIRED_KEYS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")
POINT_KEYS = ("ENTRY", "EXIT")
BOOL_KEYS = ("PERFECT",)
INT_KEYS = ("WIDTH", "HEIGHT", "SEED")


def parse_point(val_str: str, name: str) -> tuple[int, int]:
    """Parse 'x,y' string into an (x, y) tuple of ints"""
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
    """Parse all false and true strings into a bool"""
    normalized = val_str.strip().lower()
    if normalized in ("true", "1", "yes", "on"):
        return True
    if normalized in ("false", "0", "no", "off"):
        return False
    raise ConfigError(f"{name}: expected a boolean value, got '{val_str}'.")


def validate_point(
    point: tuple[int, int], width: int, height: int, name: str
) -> None:
    """Raise ConfigError if a point's x/y coordinates
    are outside the maze bounds."""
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
    """Validate that ENTRY and EXIT are boyh in-bounds and not the same cell"""
    validate_point(entry, width, height, "ENTRY")
    validate_point(exit_, width, height, "EXIT")
    if entry == exit_:
        raise ConfigError("ENTRY and EXIT cannot be identical.")


def load_config(filename: str = "config.txt") -> dict[str, Any]:
    """Read, parse and validte a KEY=VALUE config into a dict."""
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

    return config
