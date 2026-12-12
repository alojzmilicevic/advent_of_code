from common.solution import Solution


def column_ok(col):
    return len(set(col) - {"?"}) <= 1


def sweep(word, k):
    return all(column_ok(word[c::k]) for c in range(k))


def min_instructions(word):
    for k in range(1, len(word) + 1):
        if sweep(word, k):
            return k


class Day(Solution):
    def part1(self):
        return sum(min_instructions(w) for w in self.data)

    def part2(self):
        return min_instructions("".join(self.data))


Day().solve()
