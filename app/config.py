from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = Path(os.environ.get("TUTOR_DATA_DIR", ROOT / ".runtime")).resolve()
RUNTIME.mkdir(parents=True, exist_ok=True)
