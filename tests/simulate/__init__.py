"""Tests of the simulated-change generator in examples/tools/simulate."""
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[2] / "examples" / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
