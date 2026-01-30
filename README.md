# Ejercicio 2 — Grafos: Propagación de información y autoridad de URLs (Stanford Web Graph SNAP)

Este proyecto modela la circulación de información en un **grafo web dirigido** y estima la **autoridad/influencia** de URLs (representadas como IDs del dataset) mediante métricas de centralidad, principalmente **PageRank**. Adicionalmente, construye un **subgrafo explicativo** (Top-N + vecinos a 1 salto) para facilitar la interpretación y la visualización (estática e interactiva como plus).

---

## 1) Objetivo del ejercicio

- **Construir un grafo dirigido** a partir del dataset *Stanford Web Graph (SNAP)*.
- **Calcular métricas** (PageRank y otras) para estimar **autoridad/influencia** de URLs.
- **Reportar el ranking Top-20** por autoridad (PageRank) con breve análisis.
- **Construir y visualizar un subgrafo explicativo** (Top-N + vecinos de primer nivel).
- **Proponer 3 recomendaciones prácticas** para mejorar visibilidad/autoridad en un e-commerce hipotético.
- *(Opcional del enunciado)* Simulación de propagación desde un conjunto semilla (no implementada en esta versión; ver sección “Extensiones”).

---

## 2) Dataset

- **Fuente:** Stanford Web Graph (SNAP) — grafo web dirigido.
- **Archivo esperado:** `data/web-Stanford.txt`
- **Formato:** cada línea contiene un enlace dirigido `src dst` (origen → destino).
- Se ignoran líneas vacías y comentarios que empiecen por `#`.

> Nota: este dataset usa **IDs numéricos** para nodos. En el enunciado se menciona “URL”, por lo que en este proyecto se trata el **ID como proxy de URL** (URL_ID).

---

## 3) Arquitectura de la solución (flujo de proceso)

A nivel conceptual, el pipeline sigue estas etapas:

1. **Ingesta y construcción del grafo**
   - Se lee el archivo SNAP línea a línea.
   - Se construye un `nx.DiGraph()` (grafo dirigido).
   - Para acelerar, se limita el número de aristas (`MAX_EDGES`, recomendado 10k–50k).

2. **Preprocesamiento para análisis**
   - Se trabaja sobre el **componente débilmente conexo más grande (WCC)** para reducir nodos aislados y obtener un grafo más interpretable.

3. **Cálculo de métricas de centralidad**
   - **PageRank** como métrica principal de autoridad/influencia.
   - Métricas complementarias:
     - `in_degree` (cantidad de enlaces entrantes)
     - `out_degree` (cantidad de enlaces salientes)
     - `in_out_ratio` (señal de “autoridad” vs “hub”)
     - `betweenness` (aproximada) para detectar conectores/puentes

4. **Evaluación y ranking**
   - Se genera el **Top-20 por PageRank** y se exporta como CSV.
   - Se reporta un análisis breve de por qué son influyentes (con base en grados y PageRank).

5. **Subgrafo explicativo (interpretabilidad)**
   - Se seleccionan los **Top-N** nodos por PageRank.
   - Se agregan sus vecinos **a 1 salto** (predecesores y sucesores).
   - Esto crea un subgrafo que conserva contexto local de enlaces sin visualizar toda la red.

6. **Visualización**
   - **Estática (PNG):**
     - Tamaño del nodo ∝ PageRank
     - Nodos Top-N resaltados
     - Aristas dirigidas como enlaces
     - Etiquetas para Top-N
     - Leyenda explicativa
   - **Interactiva (HTML, plus):**
     - Hover muestra PageRank y grados
     - Requiere `pyvis` instalado

7. **Insights y recomendaciones**
   - Se generan estadísticas del subgrafo (nodos, aristas, densidad).
   - Se identifican “puentes” con betweenness dentro del subgrafo.
   - Se proponen **3 recomendaciones accionables** para un e-commerce hipotético.

---

## 4) Estructura del proyecto

```text
.
├── main.py
├── data/
│   └── web-Stanford.txt
├── outputs/                     # se genera automáticamente
│   ├── metrics_all_nodes.csv
│   ├── top20_pagerank.csv
│   ├── subgraph.png
│   ├── insights.txt
│   └── subgraph_interactive.html   # solo si pyvis está instalado
└── src/
    ├── __init__.py
    ├── config.py
    ├── graph_loader.py
    ├── metrics.py
    ├── visualization.py
    └── insights.py

---

##  5) Descripción de módulos
`src/config.py`

Centraliza parámetros del proyecto:

- Rutas (DATA_PATH, OUTPUT_DIR)

- Corte de aristas (MAX_EDGES)

- Parámetros de PageRank (PAGERANK_ALPHA, PAGERANK_MAX_ITER)

- Betweenness aproximado (BETWEENNESS_K, BETWEENNESS_SEED)

- Subgrafo y visualización (TOP_N_AUTH, NEIGHBOR_HOPS, etc.)

`src/graph_loader.py`

- load_graph(...): carga el grafo dirigido desde el dataset SNAP.

- get_largest_weakly_connected_component(G): extrae el WCC más grande para análisis.

`src/metrics.py`

- compute_metrics(...): calcula PageRank y métricas complementarias y retorna:

    - df_metrics: tabla por nodo

    - summary: resumen útil para interpretación

- top_n_by_pagerank(df, n): ranking Top-N por PageRank

Nota de performance: betweenness se calcula aproximado (k) para evitar costos altos en grafos grandes.

`src/visualization.py`

- build_explanatory_subgraph(G, top_nodes, hops): subgrafo Top-N + vecinos a hops.

- draw_subgraph_static(...): PNG con leyenda y etiquetas.

- export_subgraph_interactive_html(...): HTML interactivo (si pyvis está disponible).

`src/insights.py`

- Genera:

    - explicación de selección del subgrafo

    - stats del subgrafo (nodos, aristas, densidad)

    - posibles “puentes” (betweenness alto dentro del subgrafo)

    - 3 recomendaciones prácticas para e-commerce

- generate_insights_report(...): compone el reporte final en texto.

`main.py`

Orquesta el pipeline de punta a punta:

1. Carga grafo y extrae WCC

2. Calcula métricas y exporta CSVs

3. Construye subgrafo explicativo

4. Genera visualización PNG + HTML (opcional)

5. Genera reporte insights.txt

## 6) Cómo ejecutar
### 6.1. Requisitos

Python 3.9+ recomendado.

Instala dependencias:

pip install networkx pandas matplotlib tqdm


Para visualización interactiva (opcional):

pip install pyvis

### 6.2. Ejecutar el pipeline

Desde la raíz del proyecto:

python main.py

### 7) Entregables generados (outputs)

Al ejecutar main.py, se generan:

- outputs/metrics_all_nodes.csv
Métricas por nodo: PageRank, in/out-degree, ratio y betweenness.

- outputs/top20_pagerank.csv
Ranking Top-20 por autoridad (PageRank).

- outputs/subgraph.png
Visualización estática del subgrafo explicativo con:

    - nodo = ID (proxy de URL)

    - tamaño ∝ PageRank

    - arista dirigida = enlace

    - leyenda + etiquetas en nodos Top

- outputs/subgraph_interactive.html (plus, si hay pyvis)
Visualización interactiva con hover.

- outputs/insights.txt
    Reporte con:

    - resumen del grafo

    - Top-20 y análisis breve

    - justificación del subgrafo

    - stats del subgrafo

    - “puentes” (betweenness alto)

    - 3 recomendaciones accionables e-commerce

## 8) Interpretación: ¿por qué los Top-20 son influyentes?

En grafos web, PageRank aumenta cuando un nodo recibe enlaces desde nodos que también son importantes. Por eso, típicamente:

- alto in_degree → más entradas de autoridad

- out_degree puede indicar nodos “hub” que distribuyen enlaces

- in_out_ratio alto sugiere nodos que reciben mucho más de lo que enlazan

En el reporte (insights.txt) se presentan métricas de soporte (promedios de in/out en Top-20) para reforzar esta interpretación.

## 9) Nota técnica: betweenness y “nodos puente” (blindaje para evaluación)

El valor de betweenness centrality puede cambiar según:

- si se calcula en el grafo completo o en el subgrafo inducido

- si se usa cálculo exacto o aproximado por muestreo (k)

- si se considera grafo dirigido o no

En este proyecto:

- en el grafo completo se usa aproximación para mantener tiempos razonables,

- en el subgrafo explicativo se analiza el rol de conectores a nivel local.

Lo importante para interpretación es que el ranking de nodos con mayor betweenness suele ser estable y detecta nodos que conectan regiones del grafo, facilitando propagación.

## 10) Extensiones 

El enunciado menciona una simulación de propagación desde un conjunto semilla:

- seleccionar un conjunto inicial de nodos

- propagar en T pasos con probabilidad de conexión

No está implementado en esta versión, pero puede añadirse como:

    -un módulo src/propagation.py con:

        - simulate_propagation(G, seeds, T, p)

        - curva de alcance por paso

        - comparación entre semillas (Top-PR vs aleatorias)

---