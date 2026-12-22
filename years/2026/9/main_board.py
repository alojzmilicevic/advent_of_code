from enum import Enum, auto
from typing import Final

PRINT_TIME: Final = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)

CONNECTS: Final = {
    "|": {UP, DOWN},
    "-": {LEFT, RIGHT},
    "F": {DOWN, RIGHT},
    "7": {DOWN, LEFT},
    "L": {UP, RIGHT},
    "J": {UP, LEFT},
}


class Reason(Enum):
    FULL = auto()
    STUCK = auto()
    IMPOSSIBLE = auto()


class MainBoard:
    X_OFFSET: Final = 1000

    def __init__(self, data):
        self.grid = data
        self.width = len(data[0])
        self.height = len(data)
        self.real_cells = self.width * self.height - self.count("#")

    def at(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x]
        return "#"

    def copy(self):
        return MainBoard([row[:] for row in self.grid])
    
    def fits(self, trace, x, y):
        for dx, dy in (UP, DOWN, LEFT, RIGHT):
            connects = (dx, dy) in CONNECTS[trace]
            nx, ny = x + dx, y + dy
            other = self.at(nx, ny)
            if other == "#":
                if connects:
                    return False
                continue

            if other == ".":
                continue

            n_connect = (-dx, -dy) in CONNECTS[other]
            if n_connect != connects:
                return False

        return True

    def get_options(self, x, y, check_for_loops):
        options = []
        for s in CONNECTS:
            if not self.fits(s, x, y):
                continue
            if check_for_loops and self.has_loop(s, x, y):
                continue
            options.append(s)
        return options

    def find_damaged_trace(self):
        return next(
            (x, y)
            for y, row in enumerate(self.grid)
            for x, cell in enumerate(row)
            if cell == "."
        )
    
    def neighbours(self, x, y):
        return [(x + dx, y + dy) for dx, dy in (UP, DOWN, LEFT, RIGHT)]

    def solve(self, check_for_loops=False, to_check=None):
        if to_check is None:
            to_check = [(x, y) for y in range(self.height) for x in range(self.width)]

        while to_check:
            x, y = to_check.pop()
            if self.at(x, y) != ".":
                continue

            options = self.get_options(x, y, check_for_loops)
            if not options:
                return Reason.IMPOSSIBLE
            if len(options) == 1:
                self.grid[y][x] = options[0]
                to_check.extend(self.neighbours(x, y))

        if self.count(".") == 0:
            return Reason.FULL

        return Reason.STUCK

    def count(self, trace):
        return sum(row.count(trace) for row in self.grid)

    def has_loop(self, s, x, y):
        (dx, dy), _ = CONNECTS[s]
        nx, ny = x + dx, y + dy

        counter = 1
        while (nx, ny) != (x, y):
            cur = self.grid[ny][nx]
            if cur == ".":
                return False
            dx, dy = (CONNECTS[cur] - {(-dx, -dy)}).pop()
            nx, ny = nx + dx, ny + dy
            counter += 1

        return counter < self.real_cells

    def get_print_time(self):
        return sum(
            PRINT_TIME.get(component, 0) * (1 + row + self.X_OFFSET * col)
            for row, line in enumerate(self.grid)
            for col, component in enumerate(line)
        )

    def __str__(self):
        return "\n".join(" ".join(row) for row in self.grid)
