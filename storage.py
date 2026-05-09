from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

DATA_DIR = Path(__file__).parent / "data"
DATA_FILE = DATA_DIR / "sudokus.json"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_store():
    DATA_DIR.mkdir(exist_ok=True)
    if not DATA_FILE.exists():
        DATA_FILE.write_text("[]", encoding="utf-8")


def read_store() -> list[dict]:
    ensure_store()
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def write_store(items: list[dict]):
    ensure_store()
    DATA_FILE.write_text(json.dumps(items, indent=2), encoding="utf-8")


def list_sudokus() -> list[dict]:
    items = read_store()
    return sorted(items, key=lambda item: item["updated_at"], reverse=True)


def load_sudoku(sudoku_id: str) -> dict | None:
    return next((item for item in read_store() if item["id"] == sudoku_id), None)


def save_sudoku(name: str, grid: list[list[int]]) -> dict:
    items = read_store()
    item = {
        "id": str(uuid4()),
        "name": name,
        "grid": grid,
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }
    items.append(item)
    write_store(items)
    return item


def delete_sudoku(sudoku_id: str) -> bool:
    items = read_store()
    new_items = [item for item in items if item["id"] != sudoku_id]
    if len(new_items) == len(items):
        return False
    write_store(new_items)
    return True
