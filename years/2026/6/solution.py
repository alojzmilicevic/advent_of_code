# tags: bfs, orientations
from collections import deque

from common.solution import Solution
from lib.graph import undirected_graph

ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
TARGET = 2026
TEST_ANCHORS = {1: (36, 53), 2: (38, 53), 3: (39, 52)}
TEST_TARGET = 24

ORIENTATIONS = [
    lambda p: (p[0], p[1]),
    lambda p: (-p[1], p[0]),
    lambda p: (-p[0], -p[1]),
    lambda p: (p[1], -p[0]),
    lambda p: (-p[0], p[1]),
    lambda p: (p[0], -p[1]),
    lambda p: (p[1], p[0]),
    lambda p: (-p[1], -p[0]),
]


class Day(Solution):
    def graph(self):
        edges = []
        for row in self.data:
            cur, rest = row.split("-")
            for n in rest.split(","):
                edges.append((int(cur), int(n)))
        return undirected_graph(edges)

    def find_corners(self, graph: dict[int, set[int]]):
        return [k for k, v in graph.items() if len(v) == 2]

    def bfs(self, graph, start):
        q = deque([start])
        dist = {start: 0}

        while q:
            cur = q.popleft()
            for n in graph[cur] - dist.keys():
                q.append(n)
                dist[n] = dist[cur] + 1

        return dist

    def find_closest_corner(self, dists, corners, start):
        return min((c for c in corners if c != start), key=lambda c: dists[c])

    def at_distance(self, dist, k):
        return {n for n, v in dist.items() if v == k}

    def part1(self):
        graph = self.graph()

        corners = self.find_corners(graph)
        a = corners[0]
        from_a = self.bfs(graph, a)

        b = self.find_closest_corner(from_a, corners, a)
        from_b = self.bfs(graph, b)
        half = max(from_a.values()) // 2
        return (self.at_distance(from_a, half) & self.at_distance(from_b, half)).pop()

    def part2(self):
        graph = self.graph()

        corners = self.find_corners(graph)
        a = corners[0]
        from_a = self.bfs(graph, a)

        b = self.find_closest_corner(from_a, corners, a)
        from_b = self.bfs(graph, b)
        side = from_a[b]

        pos = {}
        for n in graph:
            x = (from_a[n] - from_b[n] + side) // 2
            y = from_a[n] - x
            pos[n] = (x, y)

        anchors = ANCHORS
        target = TARGET
        x, y = self.orient(pos, anchors)(pos[target])
        return f"{x},{y}"

    def orient(self, pos, anchors):
        first, (fx, fy) = next(iter(anchors.items()))
        for t in ORIENTATIONS:
            tx, ty = t(pos[first])
            dx, dy = fx - tx, fy - ty
            placed = lambda p, t=t: (t(p)[0] + dx, t(p)[1] + dy)
            if all(placed(pos[n]) == c for n, c in anchors.items()):
                return placed


Day().solve()
