from pathlib import Path
from collections import deque
from typing import Any
from abc import ABC, abstractmethod

import networkx as nx

from src.plotting.graphs import plot_graph
from src.common import AnyNxGraph

class DisjointSets:
    def __init__(self) -> None:

        self.parents: dict[Any, Any] = {}
        self.rank: dict[Any, int] = {}
        

        pass

    def make_set(self, v: Any) -> None:
        """
        Creates a set of a single element
        """

        self.parents[v] = v
        self.rank[v] = 0

        pass

    def find(self, v: Any) -> Any:
        """
        Finds the set containing v without using recursion
        """

        if v not in self.parents:
            raise ValueError(f"Node {v} not in graph")

        while self.parents[v] != v:
            v = self.parents[v]

        return v

    def union(self, u: Any, v: Any) -> None:
        """
        Unites the sets containing u and v using union by rank,
        i.e. we hang the smaller tree under the larger one
        """

        u__root = self.find(u)
        v__root = self.find(v)
        
        if u__root != v__root:
            u_rank = self.rank(u__root)
            v_rank = self.rank(v__root)
            if u_rank > v_rank:
                self.parents[v__root] = u__root
            elif v_rank > u_rank:
                self.parents[u__root] = v__root
            else:
                self.parents[u__root] = v__root
                self.rank[v__root] += 1
        

class KruskalAlgorithm:
    def __init__(self, G: AnyNxGraph) -> None:

        self.G: AnyNxGraph = G
        self.disjoint_sets: DisjointSets = DisjointSets()
        self.edges = sorted(G.edges(data=True), key = lambda x: x[2]["weight"])
        self.mst_edges: set[tuple[Any, Any]] = set()

    def run(self) -> set[tuple[Any, Any]]:

        for v in self.G:
            self.disjoint_sets.make_set(v)
            
        for edge in self.edges:
            u, v, _ = edge
            if self.disjoint_sets.find(u) != self.disjoint_sets(v):
                self.disjoint_sets.union(u, v)
                self.mst_edges.add((u, v))


if __name__ == "__main__":
    G = nx.read_edgelist(
        Path("practicum_4") / "simple_weighted_graph_9_nodes.edgelist",
        create_using=nx.Graph
    )
    plot_graph(G)

    kruskal = KruskalAlgorithm(G)
    kruskal.run()

    plot_graph(G, highlighted_edges=list(kruskal.mst_edges))

