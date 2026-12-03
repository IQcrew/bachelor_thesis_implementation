"""The xgboost model must not pay for scikit-learn at start-up, and must not take it away from others."""
import subprocess
import sys

CHECK = """
import sys
import tsel.modules.risk.xgboost_model
assert "sklearn" not in sys.modules, "scikit-learn was loaded"
assert "pandas" not in sys.modules, "pandas was loaded"
import tsel.modules.risk.logreg_model     # needs scikit-learn
assert sys.modules["sklearn"] is not None
"""


def test_import_of_the_xgboost_model_leaves_sklearn_out():
    done = subprocess.run([sys.executable, "-c", CHECK], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
