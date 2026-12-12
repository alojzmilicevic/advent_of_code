from common.solution import Solution


class Day(Solution):
    colors = "roygbv"
    n = len(colors)
    start = 0  # robot starts on colors[0] (red)

    def parse_input(self, raw):
        # Turn the program into color positions once: "obbvb" -> [1, 4, 4, 5, 4]
        return [self.colors.index(c) for c in raw]

    def get_dx(self, a, b):
        return (b - a - 1) % self.n + 1

    def get_total_dist(self, program):
        cur = self.start
        steps = 0

        for color in program:
            steps += self.get_dx(cur, color)
            cur = color

        return steps

    def part1(self):
        return self.get_total_dist(self.data)

    def part2(self):
        program = sorted(
            self.data, key=lambda color: self.get_dx(self.start, color), reverse=True
        )
        return self.get_total_dist(program)


Day().solve()
