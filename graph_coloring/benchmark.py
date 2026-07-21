import pandas as pd


if __name__ == "__main__":
    # selected_maps = ["World", "Europe", "France"]
    # results = []
    #
    # for region in selected_maps:
    #     url      = COUNTRY_GEOJSON[region]
    #     name_col = REGION_NAME_COLUMN[region]
    #     gdf      = gpd.read_file(url)
    #
    #     for solver_name, SolverClass in SOLVER_OPTIONS.items():
    #         geo_solver = GeoSolverWrapper(SolverClass, gdf, region_column=name_col)
    #
    #         # measure time
    #         start = time.perf_counter()
    #         geo_solver.run(profiling=True)
    #         geo_solver.postprocess()
    #         end   = time.perf_counter()
    #
    #         duration = end - start
    #         n_colors = geo_solver.result
    #
    #         print(f"{region} | {solver_name} → {n_colors} colors in {duration:.2f}s")
    #
    #         results.append((region, solver_name, n_colors, duration))
    #
    # # dump to CSV
    # df = pd.DataFrame(
    #     results,
    #     columns=["region", "solver", "num_colors", "duration_seconds"]
    # )
    # df.to_csv("solver_results.csv", index=False)
    # print("Wrote solver_results.csv")

    ## aufbereitung
    import pandas as pd
    import seaborn as sns
    import matplotlib.pyplot as plt

    # 1. Daten einlesen
    df = pd.read_csv("solver_results.csv")
    df["duration_ms"] = df["duration_seconds"] * 1000

    # 2. Seaborn-Theme und Colorblind-Palette
    sns.set_theme(style="whitegrid")
    palette = sns.color_palette("viridis", n_colors=df["solver"].nunique())

    # 3. Plot erzeugen
    plt.figure(figsize=(8, 4))
    ax = sns.barplot(
        data=df,
        x="region",
        y="duration_ms",
        hue="solver",
        palette=palette,
    )

    # 4. Log-Skala und Beschriftungen
    ax.set_yscale("log")
    ax.set_ylabel("Laufzeit (ms)")
    ax.set_xlabel("Region")
    ax.set_title("Laufzeit der Solver pro Region")

    # 5. Legende & Layout
    ax.legend(title="Solver", frameon=True)
    plt.tight_layout()
    plt.savefig()
