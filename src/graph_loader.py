# src/graph_loader.py

from __future__ import annotations

from typing import Optional
import networkx as nx
from tqdm import tqdm


def load_graph(path: str, max_edges: int = 50_000, directed: bool = True) -> nx.DiGraph:
    """
    Carga un grafo dirigido desde un archivo tipo SNAP.
    Formato esperado por línea: "src dst"
    Se ignoran comentarios (#...) y líneas vacías.
    """
    G = nx.DiGraph() if directed else nx.Graph()

    edges_added = 0
    lines_read = 0

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in tqdm(f, desc="Leyendo archivo", unit="líneas"):
            lines_read += 1
            if not line.strip() or line.startswith("#"):
                continue

            parts = line.strip().split()
            if len(parts) < 2:
                continue

            try:
                src, dst = int(parts[0]), int(parts[1])
            except ValueError:
                # Si el dataset no fuera numérico, aquí podrías dejarlo como string.
                src, dst = parts[0], parts[1]

            G.add_edge(src, dst)
            edges_added += 1

            if edges_added >= max_edges:
                break

    print(f"[graph_loader] Líneas leídas: {lines_read:,}")
    print(f"[graph_loader] Aristas agregadas: {G.number_of_edges():,}")
    print(f"[graph_loader] Nodos: {G.number_of_nodes():,}")
    return G


def get_largest_weakly_connected_component(G: nx.DiGraph) -> nx.DiGraph:
    """
    En grafos dirigidos, para análisis típico de webgraph conviene trabajar en el
    componente débilmente conexo más grande (WCC) para evitar nodos aislados.
    """
    if G.number_of_nodes() == 0:
        return G

    comps = list(nx.weakly_connected_components(G))
    largest = max(comps, key=len)
    sub = G.subgraph(largest).copy()
    print(f"[graph_loader] WCC más grande: {sub.number_of_nodes():,} nodos, {sub.number_of_edges():,} aristas")
    return sub
