"""Start the local web UI:  python app.py   (then it opens http://127.0.0.1:8765)

Works on macOS, Windows and Linux with Python 3.9+, no installs needed.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from abtriage.web import main  # noqa: E402

raise SystemExit(main(sys.argv[1:] or ["--open"]))
