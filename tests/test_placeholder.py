"""Placeholder test so the suite runs; replace with real tests as modules are added."""

import robotic_arm


def test_package_imports() -> None:
    """The package is importable and exposes its entry point."""
    assert callable(robotic_arm.main)
