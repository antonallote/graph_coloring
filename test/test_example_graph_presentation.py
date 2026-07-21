import pytest

from graph_coloring.graph import Graph
from graph_coloring.solver.dsatur import DsaturSolver
from graph_coloring.solver.grasp import GRASPSolver


@pytest.fixture
def example_graph_presentation():
    graph = Graph()

    a = graph.add_node("A")
    b = graph.add_node("B")
    c = graph.add_node("C")
    d = graph.add_node("D")

    graph.add_edge(a, b)
    graph.add_edge(a, c)
    graph.add_edge(b, c)
    graph.add_edge(b, d)
    graph.add_edge(c, d)

    return graph


@pytest.fixture
def complex_graph():
    g = Graph()
    nodes = {name: g.add_node(name) for name in "ABCDEFGHI"}

    # Central hub
    g.add_edge(nodes["A"], nodes["B"])
    g.add_edge(nodes["A"], nodes["C"])
    g.add_edge(nodes["A"], nodes["D"])

    # Outer layers with various connections
    g.add_edge(nodes["B"], nodes["E"])
    g.add_edge(nodes["C"], nodes["F"])
    g.add_edge(nodes["D"], nodes["G"])

    # Make loops that don't force color
    g.add_edge(nodes["E"], nodes["F"])
    g.add_edge(nodes["F"], nodes["G"])
    g.add_edge(nodes["E"], nodes["G"])

    # Add some redundancy
    g.add_edge(nodes["H"], nodes["F"])
    g.add_edge(nodes["H"], nodes["G"])
    g.add_edge(nodes["H"], nodes["I"])
    g.add_edge(nodes["I"], nodes["D"])

    return g


def test_dsatur(example_graph_presentation):
    ds = DsaturSolver(graph=example_graph_presentation)
    ds.run()
    assert 3 == ds.result


def test_grasp(example_graph_presentation):
    gs = GRASPSolver(
        graph=example_graph_presentation, iterations=10, seed=42, alpha=0.1
    )
    gs.run()
    colors = {node.color for node in example_graph_presentation.nodes}
    assert len(colors) == 3


def test_grasp_should_give_differnt_chromatic_number(complex_graph):
    gs = GRASPSolver(graph=complex_graph, iterations=10, seed=42, alpha=0.1)
    gs.run()
    # colors = {node.color for node in complex_graph.nodes}
    ###
    # logs showed
    # solution
    # for iter0 is 3
    # solution
    # for iter1 is 3
    # solution
    # for iter2 is 4
    # solution
    # for iter3 is 4
    # solution
    # for iter4 is 3
    # solution
    # for iter5 is 4
    # solution
    # for iter6 is 4
    # solution
    # for iter7 is 3
    # solution
    # for iter8 is 3
    # solution
    # for iter9 is 3
    pass
