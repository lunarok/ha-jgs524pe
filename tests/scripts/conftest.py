"""Make the CI scripts importable."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parents[2] / ".github" / "scripts"))
