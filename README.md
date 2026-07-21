# Graph Coloring Toolkit

Dieses Repository stellt eine schlanke **Beispiel-Implementierung** für das Graph-Coloring-Problem bereit, mit Fokus auf planare Graphen, die aus Landkarten (GeoJSON) erzeugt werden.


### Kernmodule

| Datei | Zweck |
|-------|-------|
| **`graph.py`** | Definiert die Klasse `Graph` samt Praktikern zum Hinzufügen von Knoten und Kanten. |
| **`geo_solver.py`** | Brücke zwischen GeoJSON-Daten und den Lösern.<br>• `GeoColoringUtility` – konvertiert GeoJSON verlustfrei in planare `Graph`-Objekte.<br>• `GeoSolverWrapper` – hält eine Utility-Instanz (*Komposition*) und ruft frei wählbare Solver auf. |

### Solver-Package

Das  Package **`solver/`** enthält drei Löser:

* `dsatur.py` – Greedy-DSATUR  
* `pyscipopt.py` – MIP über PySCIPOpt  
* `grasp.py` – GRASP-Metaheuristik  

Weitere Solver lassen sich durch zusätzliche Module im Package unkompliziert ergänzen und über den Wrapper nutzen.
Die Löser sind generisch implemntiert und können mit Graphen genutzt werden die nicht ihren Ursprung in GeoJSONs haben.

---

Beispiel-GeoJSONs befinden sich in `app.COUNTRY_GEOJSON`; eigene Karten können einfach als neue GeoJSON-Dateien hinzugefügt werden.



### Demo
1. Abhängigkeiten mit uv installieren
   ```bash
   uv sync
   ```
2. Streamlit-App starten:
   ```bash
   uv run streamlit run graph_coloring/app.py
   ```
3. In Web App loslegen zu explorieren
![Demo Screenshot](./misc/demo_example.png)

![Streamlit App](./misc/streamlit_app.png)


   
### Testing
- Eyeball-Tests 
- Unit-Tests der Kernfunktionalität within `projects/graph_coloring/test` :
  - Geografischen Graphen (z. B. Bundesländer,Regionen)
  - Speziellen Graphen (z. B. Sterngraph etc.)
