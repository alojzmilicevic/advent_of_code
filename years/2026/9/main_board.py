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
        self.component_grid = data
        self.width = len(data[0])
        self.height = len(data)


    def fits(self, trace, x, y):
        match trace:
            case "|":
                pass
            case "-":
                pass
            case "F":
                pass
            case "7":
                pass
            case "L":
                pass
            case "J":
                pass

    def get_print_time(self):
        return sum(
            PRINT_TIME.get(component, 0) * (1 + row + self.X_OFFSET * col)
            for row, line in enumerate(self.component_grid)
            for col, component in enumerate(line)
        )
