# tags: union-find, z3, linear equations
import z3

from common.solution import Solution
from lib.point2d import Point2D
from lib.union_find import UnionFind


def make_uf(data) -> UnionFind:
    uf = UnionFind()
    for row in data:
        match row.split():
            case [name, "is", "at", _]:
                uf.find(name)
            case [name, "is", _, "from", other]:
                uf.union(name, other)
            case [name, "is", "between", a, "and", b]:
                uf.union(name, a)
                uf.union(name, b)
    return uf


def pt(s):
    return Point2D(*map(int, s.split(",")))


def solve_z3(data, uf, group, target):
    s = z3.Solver()
    xs, ys = {}, {}

    def var(name):
        if name not in xs:
            # Real, not Int: some in-between names sit on half coordinates
            xs[name], ys[name] = z3.Real(f"{name}_x"), z3.Real(f"{name}_y")
        return xs[name], ys[name]

    for row in data:
        parts = row.split()
        if uf.find(parts[0]) != group:
            continue
        match parts:
            case [name, "is", "at", coords]:
                p = pt(coords)
                nx, ny = var(name)
                s.add(nx == p.x, ny == p.y)
            case [name, "is", offset, "from", other]:
                d = pt(offset)
                nx, ny = var(name)
                ox, oy = var(other)
                s.add(nx == ox + d.x, ny == oy + d.y)
            case [name, "is", "between", a, "and", b]:
                nx, ny = var(name)
                ax, ay = var(a)
                bx, by = var(b)
                s.add(2 * nx == ax + bx, 2 * ny == ay + by)

    assert s.check() == z3.sat
    m = s.model()
    tx, ty = var(target)
    x, y = m[tx].as_fraction(), m[ty].as_fraction()
    s.add(z3.Or(tx != x, ty != y))
    assert s.check() == z3.unsat, "target not uniquely determined"
    return Point2D(int(x), int(y))


class Day(Solution):
    def part1(self):
        uf = make_uf(self.data)
        target = "SHOVEL"
        group = uf.find(target)
        rows = [
            parts for row in self.data if uf.find((parts := row.split())[0]) == group
        ]
        solved = {}

        while target not in solved:
            for parts in rows:
                match parts:
                    case [name, "is", "at", coords]:
                        solved[name] = pt(coords)
                    case [name, "is", offset, "from", other] if other in solved:
                        solved[name] = solved[other] + pt(offset)
                    case [name, "is", offset, "from", other] if name in solved:
                        solved[other] = solved[name] - pt(offset)
                    case [name, "is", "between", a, "and", b] if (
                        a in solved and b in solved
                    ):
                        p = solved[a] + solved[b]
                        solved[name] = Point2D(p.x // 2, p.y // 2)

        return solved[target]

    def part2(self):
        data = self.data
        uf = make_uf(data)
        target = "X"
        target_union = uf.find(target)
        return solve_z3(data, uf, target_union, target)


Day().solve()
