from common.solution import Solution
from lib.point2d import Point2D


class Day(Solution):
    def has_square(self, row, col, data):
        return data[row][col] == "#"

    def is_square(self, row, col, i, data):
        size = i + 1
        return (
            self.has_square(row, col + size, data)
            and self.has_square(row + size, col, data)
            and self.has_square(row + size, col + size, data)
        )

    def part1(self):
        data = self.data
        n = len(data)
        total = 0

        for row in range(n):
            for col in range(n):
                if not self.has_square(row, col, data):
                    continue

                for i in range(n - max(row, col) - 1):
                    if self.is_square(row, col, i, data):
                        total += 1

        return total

    def part2(self):
        data = self.data
        trees = {
            (r, c)
            for r, row in enumerate(data)
            for c, ch in enumerate(row)
            if ch == "#"
        }
        sorted_trees = sorted(trees)
        total = 0

        for row, col in sorted_trees:
            a = Point2D(col, row)

            for row2, col2 in sorted_trees:
                if (row2, col2) == (row, col):
                    continue
                b = Point2D(col2, row2)

                delta = b - a
                if not (delta.x > 0 and delta.y >= 0):
                    continue

                edge = delta.cw_rotate()
                c = b + edge
                d = a + edge
                if (c.y, c.x) in trees and (d.y, d.x) in trees:
                    total += 1

        return total


Day().solve()
