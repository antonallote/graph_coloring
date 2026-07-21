import geopandas as gpd

from graph_coloring import GeoSolverWrapper
from graph_coloring.app import COUNTRY_GEOJSON, REGION_NAME_COLUMN
from graph_coloring.graph import Graph
from graph_coloring.solver.dsatur import DsaturSolver

# todo parametrize all that


def test_map_data():
    expected_results = {
        "Germany": 4,
        "Italy": 4,
        "Spain": 3,
        "France": 4,
        "Europe": 4,
        "World": 4,
    }
    for map, colors in expected_results.items():
        ds = GeoSolverWrapper(
            SolverClass=DsaturSolver,
            gdf=gpd.read_file(COUNTRY_GEOJSON[map]),
            region_column=REGION_NAME_COLUMN[map],
        )
        ds.run()
        assert ds.result == colors


def test_dense_graph():
    n = 10
    g = Graph()
    indices = [g.add_node(f"Node{i}") for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            g.add_edge(indices[i], indices[j])

    ds = DsaturSolver(graph=g)
    ds.run()
    assert 10 == ds.result


def test_wheel_graph():
    n = 7
    g = Graph()
    center = g.add_node("Center")
    cycle_nodes = [g.add_node(f"Node{i}") for i in range(n - 1)]

    for i in range(n - 1):
        g.add_edge(cycle_nodes[i], cycle_nodes[(i + 1) % (n - 1)])

    for node in cycle_nodes:
        g.add_edge(center, node)

    ds = DsaturSolver(graph=g)
    ds.run()
    assert ds.result == 3
