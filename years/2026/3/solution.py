from common.solution import Solution
from lib.point2d import Point2D

class Day(Solution):
    def has_square(self, row, col):
        return self.data[row][col] == "#"

    def is_square(self, row, col, i):
        size = i + 1
        return (
            self.has_square(row, col + size)
            and self.has_square(row + size, col)
            and self.has_square(row + size, col + size)
        )

    def part1(self):
        n = len(self.data)
        total = 0

        for row in range(n):
            for col in range(n):
                if not self.has_square(row, col):
                    continue

                for i in range(n - max(row, col) - 1):
                    if self.is_square(row, col, i):
                        total += 1

        return total

    def part2(self):
        p1 = Point2D(4, 0)
        p3 = Point2D(6, 4)

        step = p3 - p1
        print(step)

        step.cw_rotate()
        print(step)


Day().solve()
