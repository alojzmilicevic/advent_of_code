import pytest

from cli.targets import Target, TargetError, resolve


@pytest.mark.parametrize(
    ("numbers", "expected"),
    [
        ([], Target(2026, 9, None)),
        ([2024], Target(2024, None, None)),
        ([5], Target(2026, 5, None)),
        ([2024, 5], Target(2024, 5, None)),
        ([5, 2], Target(2026, 5, 2)),
        ([2024, 5, 2], Target(2024, 5, 2)),
    ],
)
def test_resolve(numbers, expected):
    assert resolve(numbers, latest_year=2026, default_day=9) == expected


@pytest.mark.parametrize(
    ("numbers", "kwargs", "message"),
    [
        ([5, 3], {}, "Part must be 1 or 2"),
        ([26, 1], {}, None),  # 26 is a year, so this is fine
        ([2024, 0], {}, "Day must be between"),
        ([2024, 5, 2, 1], {}, "Too many"),
        ([5, 2], {"allow_part": False}, "not a part"),
    ],
)
def test_resolve_errors(numbers, kwargs, message):
    if message is None:
        resolve(numbers, 2026, 9, **kwargs)
        return
    with pytest.raises(TargetError, match=message):
        resolve(numbers, 2026, 9, **kwargs)
