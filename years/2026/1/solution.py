from collections import Counter
from math import prod

from common.solution import Solution


class Day(Solution):
    def product_of_keys(self, items):
        return prod(int(k) for k, _ in items)

    def part1(self):
        c = Counter(self.data)
        return self.product_of_keys(c.most_common(3))

    def part2(self):
        c = Counter(self.data)
        return self.product_of_keys(c.most_common()[-3:])


Day().solve()
