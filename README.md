# Graph Coloring Toolkit

This repository provides a compact implementation of the graph-coloring problem, with a focus on planar graphs generated from geographic maps (GeoJSON).

## Core modules

| File | Purpose |
| --- | --- |
| `graph.py` | Defines the `Graph` class and helpers for adding vertices and edges. |
| `geo_solver.py` | Connects GeoJSON data to the solvers. `GeoColoringUtility` converts GeoJSON into planar `Graph` objects, while `GeoSolverWrapper` runs a selected solver. |

## Solvers

The `solver/` package includes three algorithms:

- `dsatur.py` — greedy DSATUR
- `pyscipopt.py` — mixed-integer programming with PySCIPOpt
- `grasp.py` — GRASP metaheuristic

Additional solvers can be added as modules in the package and used through the wrapper. The solvers are generic and can also color graphs that do not originate from GeoJSON data.

Example GeoJSON maps are available through `app.COUNTRY_GEOJSON`. You can add your own maps as GeoJSON files.

## Demo

1. Install the dependencies:

   ```bash
   uv sync
   ```

2. Start the Streamlit app:

   ```bash
   uv run streamlit run graph_coloring/app.py
   ```

3. Open the local URL shown by Streamlit and explore the application.

![Streamlit application](./misc/streamlit_app.png)

## Testing

Run the test suite with:

```bash
uv run pytest
```

The tests cover the core functionality, including geographic graphs such as federal states or regions and special graphs such as star graphs.
