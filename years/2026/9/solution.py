# tags:
from main_board import MainBoard, Reason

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

    def internal_solve(self, board: MainBoard, to_check=None):
        if not board: 
            return None
        
        solved = board.solve(True, to_check)

        match solved:
            case Reason.STUCK:
                x, y = board.find_damaged_trace()
                
                options = board.get_options(x, y, check_for_loops=True)
                for shape in options:
                    new_board = board.copy()
                    new_board.grid[y][x] = shape
                    result = self.internal_solve(new_board, new_board.neighbours(x, y))
                    if result:
                        return result
                return None
            case Reason.IMPOSSIBLE:
                return None
            case Reason.FULL:
                return board
            



    def part2(self):
        board = MainBoard(self.data)

        solved = self.internal_solve(board)

        return solved.get_print_time()


Day().solve()
