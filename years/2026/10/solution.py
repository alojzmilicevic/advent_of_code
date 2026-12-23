# tags: bfs, pathfinding

from common.solution import Solution
from lib.point2d import Point2D


class Grid:
    def __init__(self, rows):
        self.rows = rows
        self.height = len(rows)
        self.width = len(rows[0])

    def __str__(self):
        return "\n".join(" ".join(row) for row in self.rows)

    def find_all(self, c) -> list[Point2D]:
        """Return the positions of every c."""
        return [
            Point2D(x, y)
            for y, row in enumerate(self.rows)
            for x, cell in enumerate(row)
            if cell == c
        ]

    def find(self, c) -> Point2D:
        """Return the first c. Raises ValueError if it isn't in the grid."""
        matches = self.find_all(c)
        if not matches:
            raise ValueError(f"{c} not found in grid")
        return matches[0]

    def bfs(self, start, end):
        pass

        


class Day(Solution):
    # Example answers, checked before the real input (aoc test to run only these)
    # tests = {1: None, 2: None}

    def parse_input(self, raw):
        return [
            Grid([list(line) for line in block.splitlines()])
            for block in raw.strip().split("\n\n")
        ]

    def part1(self):
        for grid in self.test_data:
            print(grid)
            print()

    def part2(self):
        return None


Day().solve()
