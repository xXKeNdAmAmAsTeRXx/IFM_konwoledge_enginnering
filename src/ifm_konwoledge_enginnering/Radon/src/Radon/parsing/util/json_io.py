import json
from pathlib import Path

from Radon.parsing.util.errors import fail


def load_json(path: Path | str):
    """Read a JSON file; invalid JSON is reported with line and column."""
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        fail(path, "brak pliku")
    except UnicodeDecodeError as e:
        fail(path, f"plik nie jest w UTF-8 ({e.reason})")
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        fail(path, f"niepoprawny JSON: {e.msg}", line=e.lineno, column=e.colno)
