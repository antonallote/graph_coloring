import random

from graph_coloring.solver.base import BaseSolver
from graph_coloring.graph import Graph, Node


class GRASPSolver(BaseSolver):
    """Graph coloring solver using the GRASP metaheuristic.

    Combines greedy randomized construction with local search to iteratively
    improve colorings over multiple iterations.

    Attributes:
        g (Graph): The graph instance to be colored.
        iterations (int): Number of GRASP iterations to perform.
        alpha (float): Greediness-randomness trade-off parameter.
        seed (Optional[int]): Seed for random number generator.
        result (int): The number of colors used in the best found solution.
    """

    def __init__(
        self, graph: Graph, iterations=50, alpha=1.0, seed=None, *args, **kwargs
    ):
        """Initialize the GRASP solver.

        Args:
            graph (Graph): The graph to color.
            iterations (int): Number of GRASP iterations.
            alpha (float): Parameter for RCL threshold (0 = greedy, higher = more random).
            seed (Optional[int]): Random seed for reproducibility.
            *args: Additional positional arguments for BaseSolver.
            **kwargs: Additional keyword arguments for BaseSolver.
        """
        self.g = graph
        self.iterations = iterations
        self.alpha = alpha
        self.seed = seed
        if self.seed is not None:
            random.seed(self.seed)
        super().__init__(*args, **kwargs)
    
    @classmethod
    def get_parameter_info(cls):
        """Return information about configurable parameters for the UI.
        
        Returns:
            dict: Parameter information with types and default values
        """
        return {
            "iterations": {
                "type": "int",
                "default": 50,
                "min": 1,
                "max": 1000,
                "help": "Number of GRASP iterations to perform"
            },
            "alpha": {
                "type": "float",
                "default": 1.0,
                "min": 0.0,
                "max": 5.0,
                "step": 0.1,
                "help": "Greediness-randomness parameter (0=greedy, higher=more random)"
            },
            "seed": {
                "type": "int",
                "default": None,
                "min": 0,
                "max": 10000,
                "help": "Random seed for reproducibility (optional)",
                "optional": True
            }
        }

    def _solve(self, alpha: float = 1.0) -> None:
        """Perform GRASP iterations and record the best coloring found.

        Args:
            alpha (float): Greediness-randomness parameter for solution construction.

        Returns:
            None
        """
        best_coloring = None
        best_num_colors = float("inf")

        for _ in range(self.iterations):
            for node in self.g.nodes:
                node.color = -1

            self.construct_solution(alpha)
            self.local_search()

            num_colors = max(node.color for node in self.g.nodes) + 1
            if num_colors < best_num_colors:
                best_coloring = [node.color for node in self.g.nodes]
                best_num_colors = num_colors

            print(f"solution for iter{_} is {num_colors}")

        for node, color in zip(self.g.nodes, best_coloring):
            node.color = color

        self.result = max(node.color for node in self.g.nodes) + 1

    def construct_solution(self, alpha: float) -> None:
        """Construct a feasible coloring using a randomized greedy strategy.

        Builds a Restricted Candidate List (RCL) based on saturation and degree,
        selects a vertex randomly from RCL, and assigns it the smallest available color.

        Args:
            alpha (float): RCL threshold parameter.

        Returns:
            None
        """
        uncolored = list(range(len(self.g.nodes)))
        random.shuffle(uncolored)

        while uncolored:
            for idx in uncolored:
                node = self.g.nodes[idx]
                node.saturation = len(
                    {
                        self.g.nodes[n].color
                        for n in node.neighbors
                        if self.g.nodes[n].color != -1
                    }
                )

            uncolored.sort(
                key=lambda i: (-self.g.nodes[i].saturation, -self.g.nodes[i].degree())
            )

            max_sat = self.g.nodes[uncolored[0]].saturation
            rcl = [
                idx
                for idx in uncolored
                if self.g.nodes[idx].saturation >= max_sat - alpha
            ]

            selected = random.choice(rcl)
            node = self.g.nodes[selected]
            available = self.get_available_colors(node)
            node.color = min(available) if available else 0
            uncolored.remove(selected)

    def local_search(self) -> None:
        """Improve current coloring by attempting to recolor vertices to smaller indices.

        Iterates until no further improvements are possible by checking if a vertex can
        take a lower-numbered color without conflicts.

        Returns:
            None
        """
        changed = True
        while changed:
            changed = False
            for node in self.g.nodes:
                current = node.color
                for new_color in range(current):
                    if all(self.g.nodes[n].color != new_color for n in node.neighbors):
                        node.color = new_color
                        changed = True
                        break

    def get_available_colors(self, node: Node) -> set:
        """Compute the set of colors not used by the neighbors of a given node.

        Args:
            node (Node): The node for which to find available colors.

        Returns:
            set: A set of integer colors that can be assigned to the node without conflict.
        """
        used = {
            self.g.nodes[neighbor].color
            for neighbor in node.neighbors
            if self.g.nodes[neighbor].color != -1
        }
        return set(range(len(self.g.nodes))) - used
