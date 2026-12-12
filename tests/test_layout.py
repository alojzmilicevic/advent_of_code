from datetime import datetime

from common import metadata
from common.layout import Layout, days_in_year


def test_days_in_year():
    assert days_in_year(2024) == 25
    assert days_in_year(2025) == 12


def test_years_and_days(make_repo):
    layout = make_repo({2021: {1: "x", 3: "x"}, 2024: {2: "x", 10: None}})
    assert layout.years() == [2021, 2024]
    assert layout.days(2024) == [2, 10]  # numeric order, not text order
    assert layout.solved_days(2024) == [2]  # day 10 has no solution yet
    assert layout.latest_year() == 2024
    assert layout.latest_day(2024) == 10
    assert layout.next_day(2024) == 11
    assert layout.next_day(1999) == 1


def test_empty_repo(tmp_path):
    layout = Layout(tmp_path)
    assert layout.years() == []
    assert layout.latest_year() == datetime.now().year
    assert layout.latest_day(2024) is None


def test_metadata_round_trip(tmp_path):
    layout = Layout(tmp_path)
    assert metadata.day_info(2024, 1, layout) is None
    metadata.set_day_info(2024, 10, "Ten", "🔟", layout)
    metadata.set_day_info(2024, 2, "Two", "2️⃣", layout)
    assert metadata.day_info(2024, 2, layout) == {"name": "Two", "emoji": "2️⃣"}
    assert list(metadata.load(2024, layout)) == ["2", "10"]  # kept in day order
