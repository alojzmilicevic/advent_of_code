"""The Solution base class, on a day written to a temporary folder."""

import importlib.util
import sys

import pytest

from common.solution import ENV_PART, ENV_TEST_ONLY

DAY_SOURCE = """
from common.solution import Solution

class Day(Solution):
    tests = {1: 3, 2: [99]}

    def part1(self):
        return len(self.data)

    def part2(self):
        return sum(map(int, self.data))
"""


@pytest.fixture
def day_class(tmp_path):
    day_dir = tmp_path / "years" / "2099" / "1"
    (day_dir / "inputs").mkdir(parents=True)
    (day_dir / "solution.py").write_text(DAY_SOURCE, encoding="utf-8")
    (day_dir / "inputs" / "input.txt").write_text("1\n2\n3\n4\n", encoding="utf-8")
    (day_dir / "inputs" / "test.input.txt").write_text("5\n6\n7\n", encoding="utf-8")
    (tmp_path / "years" / "2099" / "metadata.json").write_text(
        '{"1": {"name": "Test Day", "emoji": "🧪"}}', encoding="utf-8"
    )
    spec = importlib.util.spec_from_file_location("day_2099_1", day_dir / "solution.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["day_2099_1"] = module  # Solution finds its folder through this
    spec.loader.exec_module(module)
    yield module.Day
    sys.modules.pop("day_2099_1", None)


def test_loads_input_and_metadata(day_class):
    day = day_class()
    assert day.data == ["1", "2", "3", "4"]
    assert (day.year, day.day) == ("2099", "1")
    assert (day.title, day.emoji) == ("Test Day", "🧪")


def test_run_tests_reports_failing_parts(day_class, capsys):
    # part 1 example: 3 lines -> 3 (pass); part 2: 5+6+7 = 18, not 99 (fail)
    assert day_class().run_tests() == {2}
    out = capsys.readouterr().out
    assert "✅ Test part 1" in out
    assert "expected 99" in out


def test_solve_skips_failing_part(day_class, capsys, monkeypatch):
    monkeypatch.delenv(ENV_PART, raising=False)
    monkeypatch.delenv(ENV_TEST_ONLY, raising=False)
    day_class().solve()
    out = capsys.readouterr().out
    assert "Part 1 → 4" in out
    assert "Part 2 → skipped (test failed)" in out


def test_solve_one_part(day_class, capsys, monkeypatch):
    monkeypatch.setenv(ENV_PART, "1")
    monkeypatch.delenv(ENV_TEST_ONLY, raising=False)
    day_class().solve()
    out = capsys.readouterr().out
    assert "Part 1 → 4" in out
    assert "Part 2" not in out  # neither run nor tested


def test_test_only_exit_code(day_class, monkeypatch, capsys):
    monkeypatch.setenv(ENV_TEST_ONLY, "1")
    monkeypatch.setenv(ENV_PART, "1")
    with pytest.raises(SystemExit) as exit_info:
        day_class().solve()
    assert exit_info.value.code == 0  # only part 1 checked, and it passes
