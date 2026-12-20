import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def filter_nondominated(df):
    feasible_df = df[df["feasible"]].copy()

    objectives = feasible_df[
        [
            "net_electric_power",
            "net_electric_power_density"
        ]
    ].to_numpy()

    nondominated = np.ones(len(objectives), dtype=bool)

    for i, candidate in enumerate(objectives):
        dominates = (
            np.all(objectives >= candidate, axis=1)
            & np.any(objectives > candidate, axis=1)
        )

        if np.any(dominates):
            nondominated[i] = False

    return feasible_df.loc[nondominated].sort_values(
        "net_electric_power"
    )




def plot_pareto_frontier(df):
    frontier = filter_nondominated(df)

    feasible = df[df["feasible"]]
    infeasible = df[~df["feasible"]]

    plt.figure(figsize=(9, 6))

    plt.scatter(
        feasible["net_electric_power"] / 1e6,
        feasible["net_electric_power_density"] / 1e3,
        color="blue",
        label="Feasible candidates"
    )

    plt.scatter(
        infeasible["net_electric_power"] / 1e6,
        infeasible["net_electric_power_density"] / 1e3,
        color="red",
        marker="x",
        label="Infeasible candidates"
    )
    plt.plot(
        frontier["net_electric_power"] / 1e6,
        frontier["net_electric_power_density"] / 1e3,
        color="blue",
        linestyle="--",
        label="Approximate Pareto frontier"
    )

    plt.xlabel("Net Electric Power (MW)")
    plt.ylabel("Net Electric Power Density (kW/m³)")
    plt.title("Net Electric Power vs. Power Density")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

