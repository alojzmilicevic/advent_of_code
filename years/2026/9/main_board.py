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


class MainBoard:
    X_OFFSET: Final = 1000

    def __init__(self, data):
        self.grid = data
        self.width = len(data[0])
        self.height = len(data)
        self.real_cells = self.width * self.height - sum(row.count("#") for row in self.grid)

    def fits(self, trace, x, y):
        for dx, dy in (UP, DOWN, LEFT, RIGHT):
            connects = (dx, dy) in CONNECTS[trace]
            nx, ny = x + dx, y + dy

            if nx < 0 or nx >= self.width or ny < 0 or ny >= self.height:
                if connects:
                    return False
                continue

            other = self.grid[ny][nx]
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

    def solve(self, check_for_loops = False):
        while True:
            changes_made = False
            for y in range(self.height):
                for x in range(self.width):
                    cur = self.grid[y][x]
                    if cur != ".":
                        continue

                    fits = 0
                    shape = ""
                    for s in CONNECTS:
                        if self.fits(s, x, y) and not (check_for_loops and self.has_loop(s, x, y)):
                            
                            fits += 1
                            shape = s
                    if fits == 1:
                        self.grid[y][x] = shape
                        changes_made = True
            if not changes_made:
                break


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
            if cur != "#":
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
