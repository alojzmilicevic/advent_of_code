# tags:
from main_board import MainBoard

from common.solution import Solution


class Day(Solution):
    tests = {
        1: [
            290521,
            ("test.b.input.txt", 50104),
            ("test.c.input.txt", 1853455),
        ],
    }

    def parse_input(self, raw):
        return [list(line) for line in raw.splitlines()]

    def part1(self):
        board = MainBoard(self.data)
        board.solve()
        
        return board.get_print_time()

    def part2(self):
        board = MainBoard(self.data)
        board.solve(check_for_loops=True)

        return board.get_print_time()


Day().solve()
