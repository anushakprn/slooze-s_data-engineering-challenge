import sys
import os

# Ensure project root is on sys.path so local packages are importable during tests
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# Ensure expected data/log directories exist before importing project modules
try:
    from config.settings import DataPaths
    DataPaths.ensure_directories()
except Exception:
    # If config isn't available yet, we'll rely on tests to create needed dirs
    pass
