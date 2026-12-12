"""Turn the numbers after a command (`aoc run 2024 5 2`) into year/day/part."""

from __future__ import annotations

from dataclasses import dataclass

from common.layout import MAX_DAY


class TargetError(ValueError):
    """The numbers don't name a valid year/day/part; the message says why."""


@dataclass(frozen=True)
class Target:
    year: int
    day: int | None  # None = every day of the year
    part: int | None  # None = both parts


def resolve(
    numbers: list[int],
    latest_year: int,
    default_day: int | None,
    allow_part: bool = True,
) -> Target:
    """
    []                 -> default_day of latest_year
    [2024]             -> every day of 2024 (any number above 25 is a year)
    [5]                -> day 5 of latest_year
    [2024, 5]          -> 2024 day 5
    [5, 2]             -> day 5 part 2 of latest_year
    [2024, 5, 2]       -> 2024 day 5 part 2
    """
    year, day, part = latest_year, default_day, None
    if len(numbers) == 1:
        if numbers[0] > MAX_DAY:
            year, day = numbers[0], None
        else:
            day = numbers[0]
    elif len(numbers) == 2:
        if numbers[0] > MAX_DAY:
            year, day = numbers
        else:
            day, part = numbers
    elif len(numbers) == 3:
        year, day, part = numbers
    elif len(numbers) > 3:
        raise TargetError("Too many numbers: give at most year, day and part")

    if day is not None and not 1 <= day <= MAX_DAY:
        raise TargetError(f"Day must be between 1 and {MAX_DAY}, got {day}")
    if part is not None and not allow_part:
        raise TargetError("This command takes a year and/or a day, not a part")
    if part is not None and part not in (1, 2):
        raise TargetError(f"Part must be 1 or 2, got {part}")
    return Target(year, day, part)
