"""Name and emoji of each day, stored in years/<year>/metadata.json:

{"1": {"name": "Historian Hysteria", "emoji": "📜"}, ...}
"""

from __future__ import annotations

import json
from pathlib import Path

from common.layout import Layout, repo


def load_file(path: Path) -> dict[str, dict]:
    """The contents of a metadata.json ({} if missing or broken)."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def load(year: int, layout: Layout = repo) -> dict[str, dict]:
    return load_file(layout.metadata_file(year))


def day_info(year: int, day: int, layout: Layout = repo) -> dict | None:
    """{"name": ..., "emoji": ...} for a day, or None."""
    return load(year, layout).get(str(day))


def set_day_info(year: int, day: int, name: str, emoji: str, layout: Layout = repo):
    data = load(year, layout)
    data[str(day)] = {"name": name, "emoji": emoji}
    # Keep days in order however they were added
    data = dict(sorted(data.items(), key=lambda kv: int(kv[0])))
    path = layout.metadata_file(year)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n"
    )
