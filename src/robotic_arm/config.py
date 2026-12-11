"""Shared helpers for reading `config/arm.toml`, the arm's calibration file."""

import tomllib
from pathlib import Path

import numpy as np

# shortcut: only found from the source tree (uv's editable install); add an env-var
# override when the Pi runs a non-editable install.
DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "config" / "arm.toml"


def read_section(path: Path, name: str) -> dict:
    """One `[name]` table of the config.

    Raises:
        FileNotFoundError, tomllib.TOMLDecodeError: missing or malformed file.
        KeyError: the section is missing.
    """
    with path.open("rb") as f:
        return tomllib.load(f)[name]


def six(values, name: str, path: Path) -> np.ndarray:
    """A per-joint config list as an array of 6 floats.

    Raises:
        ValueError: not exactly 6 values (J1..J6), naming the key and file.
    """
    a = np.asarray(values, dtype=float)
    if a.shape != (6,):
        raise ValueError(f"{path}: {name} needs 6 values (J1..J6), got {a.size}")
    return a


def signs(values, name: str, path: Path) -> np.ndarray:
    """A per-joint list of +1/-1 (direction flags).

    Raises:
        ValueError: not 6 values, or a value other than +-1.
    """
    a = six(values, name, path)
    if not np.all(np.isin(a, (-1, 1))):
        raise ValueError(f"{path}: {name} must be +1 or -1 per joint")
    return a
