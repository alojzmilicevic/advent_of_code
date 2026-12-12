# tags:
from common.solution import Solution
from main_board import MainBoard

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
        return board.get_print_time()
    
    def part2(self):
        return None


Day().solve()
