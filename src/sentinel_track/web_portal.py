from pathlib import Path

STATIC_DIR = Path(__file__).parent / "static"
PORTAL_HTML = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
