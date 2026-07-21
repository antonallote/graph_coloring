import geopandas as gpd

from graph_coloring import GeoSolverWrapper
from graph_coloring.solver.pyscipopt import PysciOptSolver
from graph_coloring.app import COUNTRY_GEOJSON, REGION_NAME_COLUMN
from graph_coloring.graph import Graph


def pytest_configure(config):
    # enable live logging
    config.option.log_cli = True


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
        print("map:", map)
        gdf = gpd.read_file(COUNTRY_GEOJSON[map])
        region_name = REGION_NAME_COLUMN[map]

        geo_solver = GeoSolverWrapper(
            PysciOptSolver, gdf=gdf, region_column=region_name
        )
        geo_solver.run()
        geo_solver.postprocess()

        assert geo_solver.result == colors


def test_dense_graph():
    n = 10
    g = Graph()
    indices = [g.add_node(f"Node{i}") for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            g.add_edge(indices[i], indices[j])

    ps = PysciOptSolver(graph=g)
    ps.run()
    assert 10 == ps.result


def test_wheel_graph():
    n = 7
    g = Graph()
    center = g.add_node("Center")
    cycle_nodes = [g.add_node(f"Node{i}") for i in range(n - 1)]

    for i in range(n - 1):
        g.add_edge(cycle_nodes[i], cycle_nodes[(i + 1) % (n - 1)])

    for node in cycle_nodes:
        g.add_edge(center, node)

    ps = PysciOptSolver(graph=g)
    ps.run()
    assert ps.result == 3
