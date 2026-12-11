class UnionFind:
    def __init__(self):
        self.parent = {}
        self.size = {}

    def _make_set(self, x):
        if x not in self.parent:
            self.parent[x] = x
            self.size[x] = 1


    def find(self, x):
        self._make_set(x)
        if self.parent[x] == x:
            return x
        self.parent[x] = self.find(self.parent[x])
        return self.parent[x]


    def union(self, x, y):
        x = self.find(x)
        y = self.find(y)

        if x == y:
            return

        if self.size[x] < self.size[y]:
            x, y = y, x

        self.parent[y] = x
        self.size[x] += self.size[y]

    def __str__(self):
        return self.draw()

    def draw(self, style="auto", max_width=120):
        """Draw each set as a tree, as the parent links are stored now.

        style: "down" (root on top), "side" (root on the left), or "auto",
        which draws top-down unless a tree would be wider than max_width.
        """
        children = {x: [] for x in self.parent}
        for x, p in self.parent.items():
            if x != p:
                children[p].append(x)
        roots = [x for x, p in self.parent.items() if x == p]

        out = []
        for root in roots:
            lines = None
            if style in ("down", "auto"):
                lines = self._block(root, children)[0]
                if style == "auto" and max(map(len, lines)) > max_width:
                    lines = None
            if lines is None:
                lines = self._side(root, children)
            out.append("\n".join(lines))
        return "\n\n".join(out)

    def _side(self, root, children):
        """Lines that draw root's subtree sideways, one name per line."""
        lines = [str(root)]

        def walk(node, prefix, last):
            lines.append(f"{prefix}{'└── ' if last else '├── '}{node}")
            kids = children[node]
            for i, kid in enumerate(kids):
                walk(kid, prefix + ("    " if last else "│   "), i == len(kids) - 1)

        kids = children[root]
        for i, kid in enumerate(kids):
            walk(kid, "", i == len(kids) - 1)
        return lines

    def _block(self, node, children, gap=3):
        """Lines that draw node's subtree, and the column the node sits in."""
        label = str(node)
        kids = children[node]
        if not kids:
            return [label], len(label) // 2

        blocks = [self._block(k, children) for k in kids]
        widths = [max(len(line) for line in lines) for lines, _ in blocks]
        height = max(len(lines) for lines, _ in blocks)

        body = []
        for row in range(height):
            parts = []
            for (lines, _), w in zip(blocks, widths):
                parts.append((lines[row] if row < len(lines) else "").ljust(w))
            body.append((" " * gap).join(parts))

        centers, offset = [], 0
        for (_, c), w in zip(blocks, widths):
            centers.append(offset + c)
            offset += w + gap

        left, right = centers[0], centers[-1]
        mid = (left + right) // 2

        bar = [" "] * (right + 1)
        if len(kids) == 1:
            bar[mid] = "│"
        else:
            for i in range(left, right + 1):
                bar[i] = "─"
            for c in centers:
                bar[c] = "┬"
            bar[left], bar[right] = "┌", "┐"
            bar[mid] = "┼" if bar[mid] == "┬" else "┴"

        start = mid - len(label) // 2
        shift = max(0, -start)
        lines = [" " * (start + shift) + label, " " * shift + "".join(bar)]
        lines += [" " * shift + line for line in body]
        return [line.rstrip() for line in lines], mid + shift
