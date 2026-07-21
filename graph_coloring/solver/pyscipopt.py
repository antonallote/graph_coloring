from pyscipopt import Model, quicksum, SCIP_PARAMSETTING

from graph_coloring.graph import Graph
from graph_coloring.solver.base import BaseSolver


class PysciOptSolver(BaseSolver):
    """Graph coloring solver using an integer linear programming formulation with PySCIPOpt.

    Constructs a binary variable x[v, k] indicating if vertex v is assigned color k,
    and y[k] indicating if color k is used, then minimizes the number of colors.

    Attributes:
        g (Graph): The graph instance to be colored.
        result (int): The number of colors used in the ILP solution.
        time_limit (float): Time limit for the solver in seconds.
        gap (float): Relative gap limit for the solver.
        threads (int): Number of threads to use.
        presolve (bool): Whether to use presolving.
        heuristics (bool): Whether to use heuristics.
    """

    def __init__(
        self, 
        graph: Graph, 
        time_limit=60.0, 
        gap=0.0, 
        threads=0, 
        presolve_mode="default", 
        heuristics=True,
        *args, 
        **kwargs
    ):
        """Initialize the PySCIPOpt solver.

        Args:
            graph (Graph): The graph to color.
            time_limit (float): Time limit in seconds (0 for no limit).
            gap (float): Relative gap limit (0 for optimal solution).
            threads (int): Number of threads (0 for automatic).
            presolve_mode (str): Presolving mode ('off', 'fast', 'default', 'aggressive').
            heuristics (bool): Whether to use heuristics.
            *args: Additional positional arguments for the BaseSolver.
            **kwargs: Additional keyword arguments for the BaseSolver.
        """
        self.g = graph
        self.time_limit = time_limit
        self.gap = gap
        self.threads = threads
        self.presolve_mode = presolve_mode
        self.heuristics = heuristics
        self.model = None
        self.constraints = {}
        super().__init__(*args, **kwargs)
    
    @classmethod
    def get_parameter_info(cls):
        """Return information about configurable parameters for the UI.
        
        Returns:
            dict: Parameter information with types and default values
        """
        return {
            "time_limit": {
                "type": "float",
                "default": 60.0,
                "min": 0.0,
                "max": 3600.0,
                "step": 1.0,
                "help": "Time limit in seconds (0 for no limit)"
            },
            "gap": {
                "type": "float",
                "default": 0.0,
                "min": 0.0,
                "max": 1.0,
                "step": 0.01,
                "help": "Relative gap limit (0 for optimal solution)"
            },
            "threads": {
                "type": "int",
                "default": 0,
                "min": 0,
                "max": 32,
                "help": "Number of threads (0 for automatic)"
            },
            "presolve_mode": {
                "type": "select",
                "default": "default",
                "options": ["off", "fast", "default", "aggressive"],
                "help": "Presolving mode"
            },
            "heuristics": {
                "type": "bool",
                "default": True,
                "help": "Whether to use heuristics"
            }
        }

    def _solve(self, *args, **kwargs) -> None:
        """Formulate and solve the ILP for graph coloring using PySCIPOpt.

        Defines binary variables x[v_idx, k] and y[k], adds constraints to ensure
        each vertex has exactly one color, adjacent vertices differ, and link x to y,
        then solves to minimize total y[k]. Updates node colors and result.

        Returns:
            None
        """
        self.model = Model("GraphColoring")
        model = self.model
        
        # Apply solver parameters
        if self.time_limit > 0:
            model.setRealParam('limits/time', self.time_limit)
        if self.gap > 0:
            model.setRealParam('limits/gap', self.gap)
        if self.threads > 0:
            model.setIntParam('parallel/maxnthreads', self.threads)
        
        # Set presolving mode
        if self.presolve_mode == "off":
            model.setPresolve(SCIP_PARAMSETTING.OFF)
        elif self.presolve_mode == "fast":
            model.setPresolve(SCIP_PARAMSETTING.FAST)
        elif self.presolve_mode == "aggressive":
            model.setPresolve(SCIP_PARAMSETTING.AGGRESSIVE)
        else:  # default
            model.setPresolve(SCIP_PARAMSETTING.DEFAULT)
            
        # Heuristics settings
        if not self.heuristics:
            model.setHeuristics(SCIP_PARAMSETTING.OFF)

        num_nodes = len(self.g.nodes)
        K = num_nodes

        x = {}
        y = {}

        for v_idx, node in enumerate(self.g.nodes):
            for k in range(K):
                x[v_idx, k] = model.addVar(vtype="B", name=f"x_{v_idx}_{k}")

        for k in range(K):
            y[k] = model.addVar(vtype="B", name=f"y_{k}")

        # Add constraints and store them for potential management
        self.constraints = {}
        
        # Each vertex must have exactly one color
        for v_idx in range(num_nodes):
            cons = model.addCons(quicksum(x[v_idx, k] for k in range(K)) == 1, 
                                name=f"vertex_{v_idx}_one_color")
            self.constraints[f"vertex_{v_idx}_one_color"] = cons

        # Adjacent vertices must have different colors
        for u_idx, node_u in enumerate(self.g.nodes):
            for v_idx in node_u.neighbors:
                if u_idx < v_idx:
                    for k in range(K):
                        cons = model.addCons(x[u_idx, k] + x[v_idx, k] <= 1, 
                                          name=f"edge_{u_idx}_{v_idx}_color_{k}")
                        self.constraints[f"edge_{u_idx}_{v_idx}_color_{k}"] = cons

        # Link x and y variables
        for v_idx in range(num_nodes):
            for k in range(K):
                cons = model.addCons(x[v_idx, k] <= y[k], 
                                  name=f"link_{v_idx}_{k}")
                self.constraints[f"link_{v_idx}_{k}"] = cons

        model.setObjective(quicksum(y[k] for k in range(K)), "minimize")
        model.optimize()

        for v_idx, node in enumerate(self.g.nodes):
            for k in range(K):
                if model.getVal(x[v_idx, k]) > 0.5:
                    node.color = k
                    break

        distinct = {node.color for node in self.g.nodes}
        self.result = len(distinct)
    
    def get_constraint_info(self):
        """Get information about the current constraints in the model.
        
        Returns:
            dict: Dictionary with constraint names and their details
        """
        if not self.model:
            return {}
            
        result = {}
        for name, cons in self.constraints.items():
            result[name] = {
                "name": name,
                "type": name.split('_')[0] if '_' in name else "custom"
            }
        return result
    
    def remove_constraint(self, constraint_name):
        """Remove a constraint from the model by name.
        
        Args:
            constraint_name (str): Name of the constraint to remove
            
        Returns:
            bool: True if constraint was removed, False otherwise
        """
        if not self.model or constraint_name not in self.constraints:
            return False
        
        try:
            cons = self.constraints[constraint_name]
            self.model.delCons(cons)
            del self.constraints[constraint_name]
            return True
        except Exception as e:
            print(f"Error removing constraint: {e}")
            return False
    
    def add_custom_constraint(self, constraint_expr, name=None):
        """Add a custom constraint to the model.
        
        Args:
            constraint_expr: The constraint expression
            name (str, optional): Name for the constraint
            
        Returns:
            str: Name of the added constraint
        """
        if not self.model:
            self.model = Model("GraphColoring")
            
        if name is None:
            name = f"custom_constraint_{len(self.constraints)}"
            
        cons = self.model.addCons(constraint_expr, name=name)
        self.constraints[name] = cons
        return name
