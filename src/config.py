from pathlib import Path

# ==============================
# Paths
# ==============================
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "web-Stanford.txt"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

# ==============================
# Graph loading
# ==============================
MAX_EDGES = 50_000  # recomendado 10k–50k para velocidad

# ==============================
# Metrics
# ==============================
PAGERANK_ALPHA = 0.85
PAGERANK_MAX_ITER = 200
BETWEENNESS_K = 500  # aproximado (None = exacto, pero pesado)
BETWEENNESS_SEED = 42

# ==============================
# Subgraph selection + visualization
# ==============================
TOP_N_AUTH = 20
NEIGHBOR_HOPS = 1  # vecinos de primer nivel (cumple enunciado)
LABEL_TOP_N = 20   # cuántos nodos etiquetar en plot
FIG_SIZE = (14, 10)
RANDOM_LAYOUT_SEED = 42

# ==============================
# Propagation (opcional)
# ==============================
PROP_T = 5
PROP_P = 0.25
PROP_SEED_SET_SIZE = 5
PROP_RANDOM_SEED = 42
