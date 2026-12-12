import json

import pytest

from common.layout import Layout


@pytest.fixture
def make_repo(tmp_path):
    """A throwaway repo. make_repo({2024: {1: source, 2: source}}, titles=...)
    writes years/2024/<day>/solution.py and metadata.json; returns its Layout."""

    def make(years: dict, titles: dict | None = None) -> Layout:
        layout = Layout(tmp_path)
        for year, days in years.items():
            for day, source in days.items():
                layout.day_dir(year, day).mkdir(parents=True)
                if source is not None:
                    layout.solution_file(year, day).write_text(source, encoding="utf-8")
            info = {
                str(day): {
                    "name": (titles or {}).get(day, f"Puzzle {day}"),
                    "emoji": "⭐",
                }
                for day in days
            }
            layout.metadata_file(year).write_text(json.dumps(info), encoding="utf-8")
        return layout

    return make
