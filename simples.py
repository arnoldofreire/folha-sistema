import sys
import tomli
from pathlib import Path

BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "tabelas"