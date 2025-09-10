from typing import Any, Protocol
from itertools import combinations

import numpy as np
import networkx as nx
import sys
sys.path.append(".")
# from src.plotting.graphs import plot_graph, plot_network_via_plotly
from src.common import AnyNxGraph 

from typing import Any

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as colors
import plotly.graph_objects as go
import networkx as nx
from networkx.drawing.nx_pydot import graphviz_layout
def plot_graph(
    G, 
    node_weights=None,
    figsize=(6, 5),
    name=None,
    highlighted_edges: list[tuple[Any, Any]] = None
):
    fig, ax = plt.subplots(1, 1, figsize=figsize)
    edge_color_list = ["black"] * len(G.edges)
    if highlighted_edges:
        for i, edge in enumerate(G.edges()):
            if edge in highlighted_edges or (edge[1], edge[0]) in highlighted_edges:
                edge_color_list[i] = "red"

    options = dict(
        ax=ax,
        font_size=12,
        node_size=500,
        edgecolors="black",
        edge_color=edge_color_list,
    )
    
    if node_weights is not None:
        # Normalize weights to [0; 1] for colormap
        weights = np.array([node_weights.get(node, 0) for node in G.nodes()])
        norm = plt.Normalize(vmin=weights.min(), vmax=weights.max())
        cmap = plt.cm.viridis
        minval = 0.2
        maxval = 1.0
        n = 100
        truncated_cmap = colors.LinearSegmentedColormap.from_list(
            "trunc({n},{a:.2f},{b:.2f})".format(n=cmap.name, a=minval, b=maxval),
            cmap(np.linspace(minval, maxval, n))
        )
        options["node_color"] = [truncated_cmap(norm(w)) for w in weights]
    else:
        options["node_color"] = "white"
    
    
    pos = nx.spring_layout(G)
    nx.draw_networkx(G, pos, **options)
    if nx.is_weighted(G):
        labels = {e: G.edges[e]["weight"] for e in G.edges}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=labels)
        
    if node_weights is not None:
        sm = plt.cm.ScalarMappable(cmap=truncated_cmap, norm=norm)
        sm.set_array(weights)
        plt.colorbar(sm, ax=ax)

    if name is not None:
        ax.set_title(name)

    plt.show()

class CentralityMeasure(Protocol):
    def __call__(self, G: AnyNxGraph) -> dict[Any, float]:
        ...


def closeness_centrality(G: AnyNxGraph) -> dict[Any, float]:

    centrality = {}
    nodes = list(G.nodes())
    n = len(nodes)
    for node in nodes:
        total_distance = sum(nx.shortest_path_length(G, source=node).values())
        centrality[node] = (n - 1) / total_distance
    return centrality


def betweenness_centrality(G: AnyNxGraph) -> dict[Any, float]: 

    centrality = {n: 0.0 for n in G.nodes()}
    nodes = list(G.nodes())
    n = len(nodes)
    for s, t in combinations(nodes, 2):
        sigma_st = len(list(nx.all_shortest_paths(G, s, t)))
        for v in nodes:
            if v != s and v != t:          
                dist_st = nx.shortest_path_length(G, s, t)
                dist_sv = nx.shortest_path_length(G, s, v)
                dist_vt = nx.shortest_path_length(G, v, t)
                if dist_sv + dist_vt == dist_st:      
                    sigma_sv = len(list(nx.all_shortest_paths(G, s, v)))
                    sigma_vt = len(list(nx.all_shortest_paths(G, v, t)))
                    centrality[v] += (sigma_sv * sigma_vt) / sigma_st
    return centrality


def eigenvector_centrality(G: AnyNxGraph) -> dict[Any, float]: 

    centrality = {}
    nodes = list(G.nodes())
    eigenvalues, eigenvectors = np.linalg.eigh(nx.adjacency_matrix(G).todense().astype(float))
    major_eigenvector = np.abs(eigenvectors[:, np.argmax(np.abs(eigenvalues))].flatten())
    for i in range(len(nodes)):
        centrality[nodes[i]] = float(major_eigenvector[i])
    return centrality   


def plot_centrality_measure(G: AnyNxGraph, measure: CentralityMeasure) -> None:
    values = measure(G)
    if values is not None:
        plot_graph(G, node_weights=values, figsize=(14, 8), name=measure.__name__)
    else:
        print(f"Implement {measure.__name__}")


if __name__ == "__main__":
    G = nx.karate_club_graph()
    
    plot_centrality_measure(G, closeness_centrality)
    plot_centrality_measure(G, betweenness_centrality)
    plot_centrality_measure(G, eigenvector_centrality)

