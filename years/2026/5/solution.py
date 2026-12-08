from factory import Factory

from common.parsing import extract_all_brackets
from common.solution import Solution


def next_level(f, level, seen, limit=None):
    new = set()
    for value in level:
        for op in f.ops:
            result = f.compute(value, op)
            if limit is not None and result > limit:
                continue
            if result not in seen:
                new.add(result)
    return new


class Day(Solution):
    def part1(self):
        data = extract_all_brackets(self.data[0])
        f = Factory(data)
        levels = [{0}]
        seen = {0}
        for _ in range(3):
            new = next_level(f, levels[-1], seen)
            seen.update(new)
            levels.append(new)

        return sum(seen)

    def part2(self):
        data = extract_all_brackets(self.data[0])
        f = Factory(data)
        levels = [{0}]
        seen = {0}
        while True:
            new = next_level(f, levels[-1], seen, limit=9999)
            if len(new) == 0:
                break
            seen.update(new)
            levels.append(new)

        return sum(seen)


Day().solve()
