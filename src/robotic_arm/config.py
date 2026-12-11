"""Shared helpers for reading `config/arm.toml`, the arm's calibration file."""

import tomllib
from collections.abc import Sequence
from pathlib import Path

import numpy as np

# shortcut: only found from the source tree (uv's editable install); add an env-var
# override when the Pi runs a non-editable install.
DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "config" / "arm.toml"


def read_section(path: Path, name: str) -> dict:
    """One `[name]` table of the config.

    Args:
        path: config file.
        name: section name, e.g. "drives".
    Returns:
        The section as a dict.
    Raises:
        FileNotFoundError, tomllib.TOMLDecodeError: missing or malformed file.
        KeyError: the section is missing.
    """
    with path.open("rb") as f:
        return tomllib.load(f)[name]


def six(values: Sequence[float], name: str, path: Path) -> np.ndarray:
    """A per-joint config list as an array of 6 floats.

    Args:
        values: the list from the config, J1..J6 (unit as named by the key).
        name, path: config key and file, for the error message.
    Returns:
        Array of 6 floats.
    Raises:
        ValueError: not exactly 6 values (J1..J6), naming the key and file.
    """
    a = np.asarray(values, dtype=float)
    if a.shape != (6,):
        raise ValueError(f"{path}: {name} needs 6 values (J1..J6), got {a.size}")
    return a


def signs(values: Sequence[float], name: str, path: Path) -> np.ndarray:
    """A per-joint list of +1/-1 (direction flags).

    Args:
        values: the list from the config, J1..J6.
        name, path: config key and file, for the error message.
    Returns:
        Array of 6 values, each +1.0 or -1.0.
    Raises:
        ValueError: not 6 values, or a value other than +-1.
    """
    a = six(values, name, path)
    if not np.all(np.isin(a, (-1, 1))):
        raise ValueError(f"{path}: {name} must be +1 or -1 per joint")
    return a
