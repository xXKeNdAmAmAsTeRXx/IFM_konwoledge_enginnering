"""Adds src/ to sys.path so pytest works even without `pip install -e .`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
