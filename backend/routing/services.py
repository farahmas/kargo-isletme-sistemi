from __future__ import annotations

from pathlib import Path
import networkx as nx
import osmnx as ox
from shapely.geometry import Point
from pyproj import Transformer

BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_PATH = BASE_DIR / "routing" / "kocaeli_drive.graphml"

_G = None
_G_PROJ = None


def _graphml_yukle(path: Path):
    if hasattr(ox, "load_graphml"):
        return ox.load_graphml(path)
    return ox.io.load_graphml(path)


def _graphml_kaydet(G, path: Path):
    if hasattr(ox, "save_graphml"):
        ox.save_graphml(G, path)
    else:
        ox.io.save_graphml(G, path)


def _kenar_uzunluklerini_ekle(G):
    if hasattr(ox, "add_edge_lengths"):
        return ox.add_edge_lengths(G)
    try:
        return ox.distance.add_edge_lengths(G)
    except Exception:
        return G


def _grafi_getir():
    global _G
    if _G is not None:
        return _G

    try:
        ox.settings.use_cache = True
        ox.settings.log_console = False
    except Exception:
        pass

    if CACHE_PATH.exists():
        G = _graphml_yukle(CACHE_PATH)
    else:
        G = ox.graph_from_place("Kocaeli, Türkiye", network_type="drive", simplify=True)
        G = _kenar_uzunluklerini_ekle(G)
        _graphml_kaydet(G, CACHE_PATH)

    G = _kenar_uzunluklerini_ekle(G)
    _G = G
    return _G


def _grafi_proj_getir():
    global _G_PROJ
    if _G_PROJ is not None:
        return _G_PROJ
    G = _grafi_getir()
    try:
        _G_PROJ = ox.project_graph(G)
    except Exception:
        _G_PROJ = G
    return _G_PROJ


def geojson_cizgi(lon1, lat1, lon2, lat2):
    return {
        "type": "LineString",
        "coordinates": [
            [float(lon1), float(lat1)],
            [float(lon2), float(lat2)],
        ],
    }


def _nearest_node_saglam(G_proj, lon, lat):
    try:
        x, y = ox.projection.project_geometry(
            Point(float(lon), float(lat)),
            to_crs=G_proj.graph.get("crs"),
        )[0].coords[0]
        return ox.distance.nearest_nodes(G_proj, X=x, Y=y)
    except Exception:
        crs_to = G_proj.graph.get("crs")
        transformer = Transformer.from_crs("EPSG:4326", crs_to, always_xy=True)
        x, y = transformer.transform(float(lon), float(lat))
        return ox.distance.nearest_nodes(G_proj, X=x, Y=y)


def en_kisa_yol_geojson_ve_mesafe(lon1, lat1, lon2, lat2):
    G = _grafi_getir()
    Gp = _grafi_proj_getir()

    try:
        bas = _nearest_node_saglam(Gp, lon1, lat1)
        bit = _nearest_node_saglam(Gp, lon2, lat2)
        rota = nx.shortest_path(G, bas, bit, weight="length")
    except Exception:
        return geojson_cizgi(lon1, lat1, lon2, lat2), 0.0

    koordinatlar = []
    toplam_m = 0.0

    for u, v in zip(rota[:-1], rota[1:]):
        edges = G.get_edge_data(u, v)
        if not edges:
            continue

        data = min(edges.values(), key=lambda d: float(d.get("length", 0.0)))
        toplam_m += float(data.get("length", 0.0))

        if data.get("geometry") is not None:
            xs, ys = data["geometry"].xy
            parca = list(zip(xs, ys))
        else:
            parca = [(G.nodes[u]["x"], G.nodes[u]["y"]), (G.nodes[v]["x"], G.nodes[v]["y"])]

        if koordinatlar and parca and koordinatlar[-1] == parca[0]:
            koordinatlar.extend(parca[1:])
        else:
            koordinatlar.extend(parca)

    geojson = {
        "type": "LineString",
        "coordinates": [[float(x), float(y)] for x, y in koordinatlar],
    }
    return geojson, (toplam_m / 1000.0)



