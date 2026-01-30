from __future__ import annotations

from typing import Dict, Tuple, Optional
import pandas as pd
import networkx as nx



def compute_pagerank(G: nx.DiGraph, alpha: float = 0.85, max_iter: int = 200) -> Dict:
    """
    PageRank (autoridad/influencia) en grafo dirigido.
    Intenta versión scipy si está disponible; si no, usa implementación estándar.
    """
    try:
        pr = nx.pagerank_scipy(G, alpha=alpha, max_iter=max_iter)  # type: ignore
        return pr
    except Exception:
        return nx.pagerank(G, alpha=alpha, max_iter=max_iter)


def compute_metrics(
    G: nx.DiGraph,
    pagerank_alpha: float = 0.85,
    pagerank_max_iter: int = 200,
    betweenness_k: Optional[int] = 500,
    betweenness_seed: int = 42,
) -> Tuple[pd.DataFrame, Dict]:
    """
    Calcula PageRank + métricas complementarias y retorna:
    - df con métricas por nodo
    - diccionario con resumen para interpretación
    """
    if G.number_of_nodes() == 0:
        df_empty = pd.DataFrame(columns=[
            "node", "pagerank", "in_degree", "out_degree", "degree_total",
            "in_out_ratio", "betweenness"
        ])
        return df_empty, {"note": "Grafo vacío"}

    pr = compute_pagerank(G, alpha=pagerank_alpha, max_iter=pagerank_max_iter)

    in_deg = dict(G.in_degree())
    out_deg = dict(G.out_degree())
    deg_total = {n: in_deg.get(n, 0) + out_deg.get(n, 0) for n in G.nodes()}

    # ratio para identificar "autoridades" (muchas entradas) vs "hubs" (muchas salidas)
    def safe_ratio(a: float, b: float) -> float:
        return float(a) / float(b) if b not in (0, 0.0) else float(a)

    in_out_ratio = {n: safe_ratio(in_deg.get(n, 0), out_deg.get(n, 0)) for n in G.nodes()}

    # Betweenness aproximado (k sample); si betweenness_k=None => exacto (no recomendado en grande)
    try:
        btw = nx.betweenness_centrality(G, k=betweenness_k, seed=betweenness_seed, normalized=True)
    except Exception:
        btw = {n: 0.0 for n in G.nodes()}

    df = pd.DataFrame({
        "node": list(G.nodes()),
        "pagerank": [pr.get(n, 0.0) for n in G.nodes()],
        "in_degree": [in_deg.get(n, 0) for n in G.nodes()],
        "out_degree": [out_deg.get(n, 0) for n in G.nodes()],
        "degree_total": [deg_total.get(n, 0) for n in G.nodes()],
        "in_out_ratio": [in_out_ratio.get(n, 0.0) for n in G.nodes()],
        "betweenness": [btw.get(n, 0.0) for n in G.nodes()],
    })

    # Rankings útiles
    top_pr = df.sort_values("pagerank", ascending=False).head(20)
    top_in = df.sort_values("in_degree", ascending=False).head(20)
    top_btw = df.sort_values("betweenness", ascending=False).head(20)

    summary = {
        "n_nodes": int(G.number_of_nodes()),
        "n_edges": int(G.number_of_edges()),
        "top20_pagerank_nodes": top_pr["node"].tolist(),
        "top20_in_degree_nodes": top_in["node"].tolist(),
        "top20_betweenness_nodes": top_btw["node"].tolist(),
        "top20_pagerank_stats": {
            "avg_in_degree": float(top_pr["in_degree"].mean()),
            "avg_out_degree": float(top_pr["out_degree"].mean()),
            "avg_in_out_ratio": float(top_pr["in_out_ratio"].mean()),
        },
    }
    return df, summary


def top_n_by_pagerank(df: pd.DataFrame, n: int = 20) -> pd.DataFrame:
    return df.sort_values("pagerank", ascending=False).head(n).reset_index(drop=True)
