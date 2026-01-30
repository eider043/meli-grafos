from __future__ import annotations

from typing import Dict, Iterable, Set, Tuple, Optional
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


def build_explanatory_subgraph(
    G: nx.DiGraph,
    top_nodes: Iterable,
    hops: int = 1,
) -> nx.DiGraph:
    """
    Construye subgrafo explicativo:
    - incluye top_nodes (por autoridad) y sus vecinos (predecesores y sucesores) hasta 'hops'
    """
    keep: Set = set(top_nodes)
    frontier: Set = set(top_nodes)

    for _ in range(hops):
        new_frontier: Set = set()
        for n in frontier:
            new_frontier.update(G.predecessors(n))
            new_frontier.update(G.successors(n))
        keep.update(new_frontier)
        frontier = new_frontier

    return G.subgraph(keep).copy()


def draw_subgraph_static(
    SG: nx.DiGraph,
    pagerank: Dict,
    top_nodes: Set,
    out_path: str,
    fig_size: Tuple[int, int] = (14, 10),
    label_top_n: int = 20,
    seed: int = 42,
) -> None:
    """
    Visualización estática con:
    - tamaño ∝ PageRank
    - top_nodes resaltados
    - labels para top_n (para cumplir "nodo=URL/ID visible")
    - leyenda y nota de escala
    """
    if SG.number_of_nodes() == 0:
        print("[visualization] Subgrafo vacío. No se genera imagen.")
        return

    # Layout
    pos = nx.spring_layout(SG, seed=seed, k=None)

    # Node sizes
    pr_values = {n: float(pagerank.get(n, 0.0)) for n in SG.nodes()}
    max_pr = max(pr_values.values()) if pr_values else 1.0

    # Escala de tamaño (evita tamaños minúsculos)
    sizes = []
    for n in SG.nodes():
        v = pr_values.get(n, 0.0)
        # escala suave: base + factor
        sizes.append(250 + 4000 * (v / max_pr if max_pr > 0 else 0))

    # Colores por grupo (top vs vecinos)
    is_top = [n in top_nodes for n in SG.nodes()]
    node_colors = ["tab:red" if t else "tab:blue" for t in is_top]

    plt.figure(figsize=fig_size)
    nx.draw_networkx_edges(SG, pos, arrows=True, alpha=0.25, width=1.0, arrowsize=10)

    nx.draw_networkx_nodes(
        SG,
        pos,
        node_size=sizes,
        node_color=node_colors,
        alpha=0.85,
        linewidths=0.8,
        edgecolors="white",
    )

    # Labels: solo para top_n por PageRank dentro del subgrafo
    label_candidates = sorted(SG.nodes(), key=lambda n: pr_values.get(n, 0.0), reverse=True)[:label_top_n]
    labels = {n: str(n) for n in label_candidates}
    nx.draw_networkx_labels(SG, pos, labels=labels, font_size=8)

    # Leyenda
    legend_elements = [
        Line2D([0], [0], marker="o", color="w", label="Top autoridad (PageRank)", markerfacecolor="tab:red", markersize=10),
        Line2D([0], [0], marker="o", color="w", label="Vecinos (hops)", markerfacecolor="tab:blue", markersize=10),
        Line2D([0], [0], color="gray", lw=2, label="Enlace (arista dirigida)"),
    ]
    plt.legend(handles=legend_elements, loc="upper right")
    plt.title("Subgrafo explicativo: tamaño ∝ PageRank | nodo = ID (proxy de URL) | arista = enlace")
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()
    print(f"[visualization] Subgrafo guardado en: {out_path}")


def export_subgraph_interactive_html(
    SG: nx.DiGraph,
    pagerank: Dict,
    top_nodes: Set,
    out_html: str,
) -> bool:
    """
    Exporta versión interactiva (bonus) usando pyvis.
    - Hover muestra pagerank y grados
    Retorna True si se generó, False si no hay pyvis.
    """
    try:
        from pyvis.network import Network
    except Exception:
        return False

    net = Network(height="750px", width="100%", directed=True, bgcolor="#ffffff")
    net.barnes_hut()

    # Normalizar tamaños
    pr_values = {n: float(pagerank.get(n, 0.0)) for n in SG.nodes()}
    max_pr = max(pr_values.values()) if pr_values else 1.0

    for n in SG.nodes():
        pr = pr_values.get(n, 0.0)
        size = 10 + 50 * (pr / max_pr if max_pr > 0 else 0)
        color = "#d62728" if n in top_nodes else "#1f77b4"

        title = (
            f"node: {n}<br>"
            f"pagerank: {pr:.6f}<br>"
            f"in_degree: {SG.in_degree(n)}<br>"
            f"out_degree: {SG.out_degree(n)}"
        )
        net.add_node(n, label=str(n), title=title, value=size, color=color)

    for u, v in SG.edges():
        net.add_edge(u, v)

    net.set_options("""
    var options = {
      "nodes": {"font": {"size": 14}},
      "edges": {"arrows": {"to": {"enabled": true}}},
      "physics": {"stabilization": true}
    }
    """)

    net.write_html(out_html)
    return True
