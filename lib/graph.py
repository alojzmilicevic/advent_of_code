from collections import defaultdict


def undirected_graph(edges):
    """Build an adjacency list from (a, b) pairs, adding each edge both ways."""
    graph = defaultdict(set)
    for a, b in edges:
        graph[a].add(b)
        graph[b].add(a)
    return graph
