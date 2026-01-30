from __future__ import annotations

from typing import Dict, List, Set, Tuple
import networkx as nx
import pandas as pd


def explain_subgraph_choice(
    top_nodes: List,
    hops: int,
) -> str:
    return (
        "Elección del subgrafo:\n"
        f"- Se seleccionaron los Top-{len(top_nodes)} nodos por PageRank (proxy de autoridad).\n"
        f"- Se agregaron vecinos a {hops} salto(s) (predecesores y sucesores) para capturar el contexto de enlaces\n"
        "  inmediato: quién transfiere autoridad hacia el top y hacia quién se distribuye.\n"
        "- Esto permite interpretar patrones locales (autoridades/hubs/puentes) sin visualizar el grafo completo.\n"
    )


def subgraph_stats(SG: nx.DiGraph, top_nodes_set: Set) -> Dict:
    if SG.number_of_nodes() == 0:
        return {"note": "Subgrafo vacío"}

    density = nx.density(SG.to_undirected())
    n_top_in_sub = sum(1 for n in SG.nodes() if n in top_nodes_set)

    # "puentes" (aprox): top betweenness dentro del subgrafo (barato vs grafo grande)
    try:
        btw_sg = nx.betweenness_centrality(SG, k=min(100, SG.number_of_nodes()), seed=42, normalized=True)
        top_bridge = sorted(btw_sg.items(), key=lambda x: x[1], reverse=True)[:5]
    except Exception:
        top_bridge = []

    return {
        "n_nodes": int(SG.number_of_nodes()),
        "n_edges": int(SG.number_of_edges()),
        "density_undirected": float(density),
        "top_nodes_in_subgraph": int(n_top_in_sub),
        "top_bridge_nodes": [(n, float(v)) for n, v in top_bridge],
    }


def actionable_recommendations_for_ecommerce() -> str:
    """
    3 ideas accionables para mejorar visibilidad/autoridad en un e-commerce hipotético,
    conectadas con intuiciones de grafos (PageRank, hubs, in-degree).
    """
    recs = [
        (
            "1) Refuerzo de enlazado interno desde hubs hacia páginas objetivo",
            "Identifica páginas 'hub' (alto out-degree: home, categorías principales, menú) y añade enlaces "
            "contextuales hacia landings de negocio (categorías estratégicas, marcas, best-sellers). "
            "Esto incrementa el flujo de autoridad (PageRank) hacia las páginas que quieres posicionar."
        ),
        (
            "2) Reducir páginas huérfanas y mejorar la arquitectura por clúster",
            "Detecta páginas con bajo in-degree (pocos enlaces entrantes) y crea caminos claros desde categorías, "
            "colecciones, módulos de 'relacionados' y 'más vendidos'. "
            "Objetivo: aumentar accesibilidad y señales internas para SEO/descubrimiento."
        ),
        (
            "3) Contenido/PR digital para ganar enlaces externos a nodos tipo 'autoridad'",
            "Crea activos enlazables: guías comparativas, hubs de contenido, glosarios, calculadoras, rankings. "
            "Promuévelos con aliados/partners/blogs. Los backlinks a estos nodos elevan su autoridad y, mediante "
            "enlazado interno, transfieren valor a categorías y productos."
        ),
    ]

    out = "Recomendaciones prácticas (e-commerce hipotético):\n"
    for title, body in recs:
        out += f"- {title}\n  {body}\n"
    return out


def generate_insights_report(
    df_metrics: pd.DataFrame,
    metrics_summary: Dict,
    sg_summary: Dict,
    top_nodes: List,
    hops: int,
) -> str:
    """
    Reporte final (texto) para entregar.
    """
    lines = []
    lines.append("=== Reporte de Insights: Autoridad y Propagación en Grafo Web ===\n")

    # Datos base
    lines.append("Resumen del grafo analizado:")
    lines.append(f"- Nodos: {metrics_summary.get('n_nodes', 'NA')}")
    lines.append(f"- Aristas: {metrics_summary.get('n_edges', 'NA')}\n")

    # Top-20 por autoridad
    lines.append("Top-20 URLs/IDs por PageRank (autoridad):")
    top20 = df_metrics.sort_values("pagerank", ascending=False).head(20)[["node", "pagerank", "in_degree", "out_degree"]]
    for _, r in top20.iterrows():
        lines.append(f"- {r['node']} | PR={r['pagerank']:.6f} | in={int(r['in_degree'])} | out={int(r['out_degree'])}")
    lines.append("")

    # Interpretación rápida
    stats = metrics_summary.get("top20_pagerank_stats", {})
    if stats:
        lines.append("Interpretación rápida del Top-20:")
        lines.append(f"- Promedio in-degree (Top-20 PR): {stats.get('avg_in_degree', 0):.2f}")
        lines.append(f"- Promedio out-degree (Top-20 PR): {stats.get('avg_out_degree', 0):.2f}")
        lines.append(f"- Promedio in/out ratio (Top-20 PR): {stats.get('avg_in_out_ratio', 0):.2f}")
        lines.append("  (En general, alta autoridad suele correlacionar con alto in-degree: muchos enlaces entrantes.)\n")

    # Subgrafo
    lines.append(explain_subgraph_choice(top_nodes, hops))
    lines.append("Resumen del subgrafo explicativo:")
    for k, v in sg_summary.items():
        lines.append(f"- {k}: {v}")
    lines.append("")

    # Puentes
    bridges = sg_summary.get("top_bridge_nodes", [])
    if bridges:
        lines.append("Posibles 'puentes' (betweenness alto) dentro del subgrafo:")
        for n, v in bridges:
            lines.append(f"- {n} | betweenness~ {v:.6f}")
        lines.append("")

    # Recomendaciones
    lines.append(actionable_recommendations_for_ecommerce())

    return "\n".join(lines)
