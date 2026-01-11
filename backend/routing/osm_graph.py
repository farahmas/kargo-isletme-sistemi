from pathlib import Path
import osmnx as ox


ox.settings.use_cache = True
ox.settings.log_console = False

CACHE_DIR = Path(__file__).resolve().parent / "cache"
CACHE_DIR.mkdir(exist_ok=True)

GRAPH_PATH = CACHE_DIR / "kocaeli_drive.graphml"


def surus_grafini_getir(force_download: bool = False):
    
    if GRAPH_PATH.exists() and not force_download:
        G = ox.load_graphml(GRAPH_PATH)
        return G

    
    yer = "Kocaeli, Turkey"

    G = ox.graph_from_place(yer, network_type="drive", simplify=True)

    G = ox.distance.add_edge_lengths(G)

    ox.save_graphml(G, GRAPH_PATH)
    return G


