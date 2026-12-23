from collections import deque

from lib.point2d import Point2D
from lib.util import DOWN, LEFT, RIGHT, UP


class Grid:
    """A puzzle map made of single characters, addressed with Point2D."""

    def __init__(self, rows):
        self.rows = rows
        self.height = len(rows)
        self.width = len(rows[0])

    def __str__(self):
        return "\n".join(" ".join(row) for row in self.rows)

    def find_all(self, c) -> list[Point2D]:
        """Return the positions of every c."""
        return [
            Point2D(x, y)
            for y, row in enumerate(self.rows)
            for x, cell in enumerate(row)
            if cell == c
        ]

    def find(self, c) -> Point2D:
        """Return the first c. Raises ValueError if it isn't in the grid."""
        matches = self.find_all(c)
        if not matches:
            raise ValueError(f"{c} not found in grid")
        return matches[0]

    def in_bounds(self, p: Point2D) -> bool:
        return 0 <= p.x < self.width and 0 <= p.y < self.height

    def at(self, p: Point2D):
        return self.rows[p.y][p.x]

    def bfs(self, start: Point2D, target: str, walls: str = "#") -> int | None:
        """Steps from start to the nearest target, or None if unreachable.
        Every character in walls blocks the way."""
        q = deque([start])
        dist = {start: 0}

        while q:
            cur = q.popleft()
            if self.at(cur) == target:
                return dist[cur]

            for d in (UP, DOWN, LEFT, RIGHT):
                p = cur + d
                if p not in dist and self.in_bounds(p) and self.at(p) not in walls:
                    q.append(p)
                    dist[p] = dist[cur] + 1

        return None
