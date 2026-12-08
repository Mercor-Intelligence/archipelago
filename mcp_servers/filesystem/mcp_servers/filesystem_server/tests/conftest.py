import sys
from pathlib import Path

# Tools import siblings as top-level modules (``from utils...``), as main.py does.
SERVER_DIR = Path(__file__).resolve().parents[1]
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))
