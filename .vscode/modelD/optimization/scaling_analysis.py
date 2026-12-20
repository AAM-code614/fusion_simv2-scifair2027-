import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import linregress

def analyze_power_scaling(df):

    # Select feasible candidates in the approximately
    # geometrically similar regime
    selected = df[
        (df["feasible"]) &
        (df["source"] == "Randomized sweep") &
        (df["min_power_mw"] <= 1200)
    ]

    # Select the highest-density candidate at each threshold
    best = selected.loc[
        selected.groupby("min_power_mw")[
            "net_electric_power_density"
        ].idxmax()
    ].sort_values("net_electric_power")

    power = best["net_electric_power"].to_numpy() / 1e6
    density = best["net_electric_power_density"].to_numpy() / 1e3

    # Log-log linear regression
    regression = linregress(
        np.log(power),
        np.log(density)
    )

    exponent = regression.slope
    coefficient = np.exp(regression.intercept)
    r_squared = regression.rvalue**2

    print("Theoretical exponent:", -0.5)
    print("Numerical exponent:", exponent)
    print("Coefficient:", coefficient)
    print("R-squared:", r_squared)

    return best, regression


def plot_power_scaling(frontier, best):

    power = best["net_electric_power"].to_numpy() / 1e6
    density = best["net_electric_power_density"].to_numpy() / 1e3

    # Calculate theoretical coefficient
    coefficients = density * np.sqrt(power)

    C_theoretical = np.exp(
        np.mean(np.log(coefficients))
    )

    print("Theoretical coefficient:", C_theoretical)

    # Extract entire Pareto frontier
    frontier_power = (
        frontier["net_electric_power"].to_numpy() / 1e6
    )

    frontier_density = (
        frontier["net_electric_power_density"].to_numpy() / 1e3
    )

    # Generate theoretical scaling curve
    power_range = np.linspace(
        frontier_power.min(),
        frontier_power.max(),
        500
    )

    theoretical_density = C_theoretical * power_range**(-0.5)

    plt.figure(figsize=(9, 6))

    plt.scatter(
        frontier_power,
        frontier_density,
        color="blue",
        label="Non-dominated candidates"
    )

    plt.plot(
        power_range,
        theoretical_density,
        color="red",
        linestyle="--",
        label="Theoretical scaling (exponent = -0.5)"
    )

    plt.xlabel("Net Electric Power (MW)")
    plt.ylabel("Net Electric Power Density (kW/m³)")
    plt.title("Theoretical Scaling vs. Pareto Frontier")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

    return C_theoretical


def analyze_geometry_limited_scaling(frontier):

    # Select candidates within 1% of the
    # major radius upper bound
    selected = frontier[
        (frontier["feasible"]) &
        (frontier["major_radius"] >= 9.9)
    ].copy()

    selected = selected.sort_values(
        "net_electric_power"
    )

    power = selected["net_electric_power"].to_numpy() / 1e6

    density = (
        selected["net_electric_power_density"].to_numpy()
        / 1e3
    )

    regression = linregress(
        np.log(power),
        np.log(density)
    )

    exponent = regression.slope
    coefficient = np.exp(regression.intercept)
    r_squared = regression.rvalue**2

    print("Selected candidates:", len(selected))
    print("Theoretical exponent:", -1.0)
    print("Numerical exponent:", exponent)
    print("Coefficient:", coefficient)
    print("R-squared:", r_squared)

    return selected, regression

def calc_theoretical_transition(
    major_radius=10.0,
    aspect_ratio=4.0,
    elongation=2.0,
    wall_loading=2e6,
    efficiency=0.3336443181818182
):
    minor_radius = major_radius / aspect_ratio

    volume = (
        2 * np.pi**2
        * major_radius
        * minor_radius**2
        * elongation
    )

    a = minor_radius
    b = elongation * minor_radius

    h = ((a - b) / (a + b))**2

    perimeter = (
        np.pi * (a + b)
        * (1 + 3*h / (10 + np.sqrt(4 - 3*h)))
    )

    surface_area = (
        2 * np.pi * major_radius * perimeter
    )

    neutron_power = wall_loading * surface_area

    fusion_power = neutron_power * (17.6 / 14.1)

    net_power = efficiency * fusion_power

    power_density = net_power / volume

    return net_power, power_density

def calc_theoretical_power_density(
    power,
    transition_power,
    transition_density
):
    return np.where(
        power <= transition_power,
        transition_density * (power / transition_power)**(-0.5),
        transition_density * (power / transition_power)**(-1.0)
    )

def plot_piecewise_scaling(frontier):

    P_t, D_t = calc_theoretical_transition()

    power = frontier["net_electric_power"].to_numpy()
    density = frontier["net_electric_power_density"].to_numpy()

    power_range = np.linspace(
        power.min(),
        power.max(),
        500
    )

    theoretical_density = calc_theoretical_power_density(
        power_range,
        P_t,
        D_t
    )

    plt.figure(figsize=(9, 6))

    plt.scatter(
        power / 1e6,
        density / 1e3,
        color="blue",
        label="Non-dominated candidates"
    )

    plt.plot(
        power_range / 1e6,
        theoretical_density / 1e3,
        color="red",
        linestyle="--",
        label="Analytical piecewise model"
    )

    plt.axvline(
        P_t / 1e6,
        color="gray",
        linestyle=":",
        label=f"Transition: {P_t / 1e6:.1f} MW"
    )

    plt.xlabel("Net Electric Power (MW)")
    plt.ylabel("Net Electric Power Density (kW/m³)")
    plt.title("Analytical Scaling Model vs. Pareto Frontier")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()


def analyze_piecewise_error(frontier):

    P_t, D_t = calc_theoretical_transition()

    power = frontier["net_electric_power"].to_numpy()
    density = frontier["net_electric_power_density"].to_numpy()

    predicted_density = calc_theoretical_power_density(
        power,
        P_t,
        D_t
    )

    relative_error = (
        (density - predicted_density)
        / predicted_density
    ) * 100

    print("Mean relative error (%):",
          np.mean(relative_error))

    print("Mean absolute percentage error (%):",
          np.mean(np.abs(relative_error)))

    print("Maximum absolute percentage error (%):",
          np.max(np.abs(relative_error)))

    return relative_error