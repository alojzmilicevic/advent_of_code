# tags: bfs, pathfinding
import math

from common.solution import Solution
from lib.grid import Grid


class Day(Solution):
    tests = {1: 48384}

    def parse_input(self, raw):
        return [
            Grid([list(line) for line in block.splitlines()])
            for block in raw.strip().split("\n\n")
        ]

    def part1(self):
        return math.prod(
            sum(grid.bfs(robot, "S") for robot in grid.find_all("@"))
            for grid in self.data
        )

    def part2(self):
        return None


Day().solve()
