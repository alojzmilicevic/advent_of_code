from cli import aoc_client, scaffold
from common import metadata
from common.layout import Layout


def test_create_day_offline(tmp_path, monkeypatch):
    def no_network(*args, **kwargs):
        raise aoc_client.AocError("offline")

    monkeypatch.setattr(aoc_client, "fetch_title", no_network)
    monkeypatch.setattr(aoc_client, "fetch_input", no_network)
    monkeypatch.delenv("AOC_SESSION", raising=False)
    layout = Layout(tmp_path)

    assert scaffold.create_day(2099, 3, layout=layout)
    assert layout.solution_file(2099, 3).read_text(encoding="utf-8") == (
        scaffold.SOLUTION_TEMPLATE
    )
    assert layout.input_file(2099, 3).exists()
    assert layout.input_file(2099, 3, "test.input.txt").exists()
    assert (layout.year_dir(2099) / "__init__.py").exists()
    # No title from the site: falls back to "Day 3" and the default emoji
    assert metadata.day_info(2099, 3, layout) == {"name": "Day 3", "emoji": "🎄"}

    # A second time does nothing
    assert not scaffold.create_day(2099, 3, layout=layout)
