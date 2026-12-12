from typing import Final

PRINT_TIME: Final = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


class MainBoard:
    X_OFFSET: Final = 1000

    def __init__(self, data):
        self.component_grid = data
        self.width = len(data[0])
        self.height = len(data)

    def get_print_time(self):
        return sum(
            PRINT_TIME.get(component, 0) * (1 + row + self.X_OFFSET * col)
            for row, line in enumerate(self.component_grid)
            for col, component in enumerate(line)
        )
