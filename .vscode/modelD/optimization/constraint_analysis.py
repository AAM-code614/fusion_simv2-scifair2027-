import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from optimization.bounds import REACTOR_BOUNDS

def calc_constraint_utilization(frontier):

    utilization = pd.DataFrame(index=frontier.index)

    utilization["net_power_mw"] = (
        frontier["net_electric_power"] / 1e6
    )

    utilization["Greenwald"] = (
        frontier["greenwald_fraction"]
    )

    utilization["Normalized beta"] = (
        frontier["normalized_beta"] / 3.0
    )

    utilization["Safety factor"] = (
        3.0 / frontier["q95"]
    )

    utilization["Wall loading"] = (
        frontier["neutron_wall_loading"] / 2e6
    )

    utilization["Ion temperature"] = (
        frontier["central_ion_temperature"] / 40.0
    )

    utilization["Electron temperature"] = (
        frontier["central_electron_temperature"] / 40.0
    )

    utilization["Ignition"] = (
        frontier["ignition_margin"]
    )

    return utilization.sort_values("net_power_mw")


def plot_constraint_utilization(utilization):

    utilization = utilization.sort_values("net_power_mw")

    power = utilization["net_power_mw"].to_numpy()

    constraints = utilization.drop(
        columns=["net_power_mw"]
    )

    values = constraints.to_numpy().T * 100

    fig, ax = plt.subplots(figsize=(14, 5))

    im = ax.imshow(
        values,
        cmap="YlOrRd",
        aspect="auto",
        vmin=0,
        vmax=100
    )

    ax.set_xticks(np.arange(len(power)))
    ax.set_xticklabels(
        [f"{p:.1f}" for p in power],
        rotation=45,
        ha="right"
    )

    ax.set_yticks(np.arange(len(constraints.columns)))
    ax.set_yticklabels(constraints.columns)

    # Annotate each cell
    for i in range(values.shape[0]):
        for j in range(values.shape[1]):

            value = values[i, j]

            ax.text(
                j, i,
                f"{value:.1f}",
                ha="center",
                va="center",
                fontsize=8,
                color="white" if value >= 85 else "black"
            )

    fig.colorbar(
        im,
        ax=ax,
        label="Constraint Utilization (%)"
    )

    ax.set_xlabel("Net Electric Power (MW)")
    ax.set_title(
        "Physical Constraint Utilization Along Pareto Frontier"
    )

    plt.tight_layout()
    plt.show()


def summarize_constraint_utilization(utilization):

    constraints = utilization.drop(
        columns=["net_power_mw"]
    )

    summary = pd.DataFrame({
        "Minimum (%)": constraints.min() * 100,
        "Mean (%)": constraints.mean() * 100,
        "Maximum (%)": constraints.max() * 100,
        "Near-active count": (constraints >= 0.99).sum(),
        "Near-active frequency (%)": (
            (constraints >= 0.99).mean() * 100
        )
    })

    return summary

def plot_constraint_summary(summary):

    frequency = summary[
        "Near-active frequency (%)"
    ].sort_values()

    plt.figure(figsize=(8, 5))

    bars = plt.barh(
        frequency.index,
        frequency.values
    )

    plt.bar_label(bars, fmt="%.0f%%", padding=4)

    plt.xlim(0, 110)
    plt.xlabel("Near-active Frequency (%)")
    plt.title("Frequency of Near-active Constraints")
    plt.tight_layout()
    plt.show()


def calc_bound_utilization(frontier):

    parameter_names = [
        "major_radius",
        "aspect_ratio",
        "elongation",
        "triangularity",
        "magnetic_field_strength",
        "plasma_current",
        "avg_fuel_density",
        "avg_ion_temperature",
        "avg_electron_temperature",
        "density_exponent",
        "ion_temperature_exponent",
        "electron_temperature_exponent"
    ]

    utilization = pd.DataFrame(index=frontier.index)

    utilization["net_power_mw"] = (
        frontier["net_electric_power"] / 1e6
    )

    for name, (lower, upper) in zip(
        parameter_names, REACTOR_BOUNDS
    ):

        values = frontier[name].to_numpy()

        # Convert density back to optimizer units
        if name == "avg_fuel_density":
            values = values / 1e19

        utilization[name] = (
            (values - lower) / (upper - lower)
        )

    return utilization.sort_values("net_power_mw")

def plot_bound_utilization(utilization):

    power = utilization["net_power_mw"].to_numpy()

    parameters = utilization.drop(
        columns=["net_power_mw"]
    )

    values = parameters.to_numpy().T * 100

    fig, ax = plt.subplots(figsize=(15, 8))

    im = ax.imshow(
        values,
        cmap="RdBu_r",
        aspect="auto",
        vmin=0,
        vmax=100
    )

    ax.set_xticks(np.arange(len(power)))
    ax.set_xticklabels(
        [f"{p:.1f}" for p in power],
        rotation=45,
        ha="right"
    )

    ax.set_yticks(np.arange(len(parameters.columns)))
    ax.set_yticklabels([
        name.replace("_", " ").title()
        for name in parameters.columns
    ])

    for i in range(values.shape[0]):
        for j in range(values.shape[1]):

            value = values[i, j]

            ax.text(
                j, i,
                f"{value:.1f}",
                ha="center",
                va="center",
                fontsize=8,
                color=(
                    "white"
                    if value <= 20 or value >= 80
                    else "black"
                )
            )

    fig.colorbar(
        im,
        ax=ax,
        label="Normalized Position Within Bounds (%)"
    )

    ax.set_xlabel("Net Electric Power (MW)")
    ax.set_title("Optimization Variable Bound Utilization")

    plt.tight_layout()
    plt.show()


def summarize_bound_utilization(utilization):

    parameters = utilization.drop(
        columns=["net_power_mw"]
    )

    return pd.DataFrame({
        "Minimum (%)": parameters.min() * 100,
        "Mean (%)": parameters.mean() * 100,
        "Maximum (%)": parameters.max() * 100,
        "Near lower bound (%)": (
            (parameters <= 0.01).mean() * 100
        ),
        "Near upper bound (%)": (
            (parameters >= 0.99).mean() * 100
        )
    })

