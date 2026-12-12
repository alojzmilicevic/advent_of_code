import pytest

from cli.aoc import build_parser, normalize_argv


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["-run", "5", "2"], ["run", "5", "2"]),
        (["-t"], ["test"]),
        (["-n"], ["new"]),
        (["--download", "2024", "5"], ["download", "2024", "5"]),
        (["run", "5"], ["run", "5"]),
        ([], []),
    ],
)
def test_old_flags_still_work(argv, expected):
    assert normalize_argv(argv) == expected


def test_parser_reads_numbers():
    args = build_parser().parse_args(["run", "2024", "5", "2"])
    assert (args.command, args.numbers) == ("run", [2024, 5, 2])


def test_parser_rejects_words():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["run", "five"])
