from __future__ import annotations

import os
from pathlib import Path

from src.config import (
    DATA_PATH,
    OUTPUT_DIR,
    MAX_EDGES,
    PAGERANK_ALPHA,
    PAGERANK_MAX_ITER,
    BETWEENNESS_K,
    BETWEENNESS_SEED,
    TOP_N_AUTH,
    NEIGHBOR_HOPS,
    LABEL_TOP_N,
    FIG_SIZE,
    RANDOM_LAYOUT_SEED,
)
from src.graph_loader import load_graph, get_largest_weakly_connected_component
from src.metrics import compute_metrics, top_n_by_pagerank, compute_pagerank
from src.visualization import (
    build_explanatory_subgraph,
    draw_subgraph_static,
    export_subgraph_interactive_html,
)
from src.insights import subgraph_stats, generate_insights_report


def ensure_output_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def main():
    ensure_output_dir(OUTPUT_DIR)

    # 1) Cargar grafo (recortado a MAX_EDGES)
    print("== Cargando grafo ==")
    G = load_graph(str(DATA_PATH), max_edges=MAX_EDGES, directed=True)

    # trabajar con el componente débilmente conexo más grande
    G = get_largest_weakly_connected_component(G)

    # 2) Métricas
    print("\n== Calculando métricas ==")
    df_metrics, summary = compute_metrics(
        G,
        pagerank_alpha=PAGERANK_ALPHA,
        pagerank_max_iter=PAGERANK_MAX_ITER,
        betweenness_k=BETWEENNESS_K,
        betweenness_seed=BETWEENNESS_SEED,
    )

    # Guardar métricas completas
    out_metrics_all = OUTPUT_DIR / "metrics_all_nodes.csv"
    df_metrics.to_csv(out_metrics_all, index=False)
    print(f"[main] Guardado: {out_metrics_all}")

    # Top-20 por PageRank
    top_df = top_n_by_pagerank(df_metrics, n=TOP_N_AUTH)
    out_top20 = OUTPUT_DIR / "top20_pagerank.csv"
    top_df.to_csv(out_top20, index=False)
    print(f"[main] Guardado: {out_top20}")

    print("\n== Top-20 por PageRank ==")
    print(top_df[["node", "pagerank", "in_degree", "out_degree"]].to_string(index=False))

    # 3) Subgrafo explicativo (Top-N + vecinos a 1 hop)
    print("\n== Construyendo subgrafo explicativo ==")
    top_nodes = top_df["node"].tolist()
    top_nodes_set = set(top_nodes)

    SG = build_explanatory_subgraph(G, top_nodes=top_nodes, hops=NEIGHBOR_HOPS)

    # Recalcular PageRank para G (o reusar aproximación del df)
    # Aquí lo recalculamos para tener un dict consistente (si cambiaste alpha/iter)
    pr = compute_pagerank(G, alpha=PAGERANK_ALPHA, max_iter=PAGERANK_MAX_ITER)

    # 4) Visualización estática (con labels + leyenda + top resaltado)
    out_png = OUTPUT_DIR / "subgraph.png"
    draw_subgraph_static(
        SG,
        pagerank=pr,
        top_nodes=top_nodes_set,
        out_path=str(out_png),
        fig_size=FIG_SIZE,
        label_top_n=LABEL_TOP_N,
        seed=RANDOM_LAYOUT_SEED,
    )

    # 4b) visualización interactiva 
    out_html = OUTPUT_DIR / "subgraph_interactive.html"
    ok_html = export_subgraph_interactive_html(
        SG,
        pagerank=pr,
        top_nodes=top_nodes_set,
        out_html=str(out_html),
    )
    if ok_html:
        print(f"[main] Interactivo generado: {out_html}")
    else:
        print("[main] No se generó HTML interactivo (pyvis no instalado). "
              "Si quieres el plus: pip install pyvis")

    # 5) Insights: por qué subgrafo + stats + 3 recomendaciones accionables
    print("\n== Generando insights ==")
    sg_sum = subgraph_stats(SG, top_nodes_set=top_nodes_set)

    report = generate_insights_report(
        df_metrics=df_metrics,
        metrics_summary=summary,
        sg_summary=sg_sum,
        top_nodes=top_nodes,
        hops=NEIGHBOR_HOPS,
    )

    out_report = OUTPUT_DIR / "insights.txt"
    out_report.write_text(report, encoding="utf-8")
    print(f"[main] Guardado: {out_report}")

    print("\n== Listo. Entregables en outputs/ ==")
    print("- metrics_all_nodes.csv")
    print("- top20_pagerank.csv")
    print("- subgraph.png")
    print("- insights.txt")
    if ok_html:
        print("- subgraph_interactive.html")


if __name__ == "__main__":
    main()
