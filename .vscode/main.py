from modelD.optimization.optimizer import (
    optimize_reactor,
    create_reactor_parameters
)
from modelD.optimization.objectives import (
    maximize_net_electric_power,
    maximize_fusion_to_electric_efficiency,
    maximize_net_electric_power_density
)

from modelD.simulation.simreactor import eval_reactor
from modelD.optimization.constraints import calc_constraint_residuals
from modelD.optimization.pareto import pareto_sweep, export_pareto_results
from modelD.optimization.pareto_analysis import filter_nondominated, plot_pareto_frontier
from modelD.optimization.scaling_analysis import analyze_power_scaling, plot_power_scaling, analyze_geometry_limited_scaling, calc_theoretical_transition, plot_piecewise_scaling, analyze_piecewise_error
from modelD.optimization.constraint_analysis import calc_constraint_utilization, plot_constraint_utilization, summarize_constraint_utilization, plot_constraint_summary, calc_bound_utilization, summarize_bound_utilization, plot_bound_utilization
from modelD.optimization.bounds import REACTOR_BOUNDS, get_magnetic_field_bounds
from modelD.optimization.sensitivity import magnetic_field_sweep, export_sensitivity_results
import numpy as np
import pandas as pd



"""
min_power = 400e6
result = optimize_reactor(50, maximize_net_electric_power_density, min_power)

print("Optimization successful:", result.success)
print("Message:", result.message)
print("Generations:", result.nit)
print("Objective evaluations:", result.nfev)

best_parameters = create_reactor_parameters(result.x)
best_results = eval_reactor(best_parameters)
residuals = calc_constraint_residuals(best_results, min_power)

print("Best Parameters:", best_parameters)
print("Best Results:", best_results)
print("Constraint Residuals:", residuals)
print("Feasible:", np.all(residuals >= 0))


MIN_POWER_LEVELS_MW = np.arange(200, 1801, 200)

for seed in [42, 43, 44]:

    pareto_results = pareto_sweep(
        min_power_levels_mw=MIN_POWER_LEVELS_MW,
        seed=seed
    )

    df = export_pareto_results(
        pareto_results,
        f"pareto_seed{seed}.csv"
    )

print(df.shape)

df_combined = pd.concat(
[
    pd.read_csv("pareto_seed42.csv"),
    pd.read_csv("pareto_seed43.csv"),
    pd.read_csv("pareto_seed44.csv")
],
ignore_index=True
)

df_combined.to_csv("pareto_combined.csv", index=False)

print(df_combined.shape)

frontier = filter_nondominated(df_combined)

plot_pareto_frontier(df_combined)




x0 = np.array([
    9.9773214,      # Major radius (m)
    2.6580351,      # Aspect ratio
    1.9996099,      # Elongation
    0.4418682,      # Triangularity
    7.0491025,      # Magnetic field (T)
    24.9336092,     # Plasma current (MA)
    5.09691411,     # Average fuel density (10^19 m^-3)
    24.9430604,     # Average ion temperature (keV)
    15.3625031,     # Average electron temperature (keV)
    0.16227419,     # Density exponent
    0.54530132,     # Ion temperature exponent
    0.51103035      # Electron temperature exponent
])

min_power = 1800e6

initial_parameters = create_reactor_parameters(x0)
initial_results = eval_reactor(initial_parameters)

initial_residuals = calc_constraint_residuals(
    initial_results,
    min_power
)

print("Initial net power (MW):",
      initial_results.net_electric_power / 1e6)

print("Initial power density (kW/m³):",
      initial_results.net_electric_power_density / 1e3)

print("Initial constraint residuals:", initial_residuals)
print("Initial feasibility:", np.all(initial_residuals >= 0))

result = optimize_reactor(
    seed=42,
    objective=maximize_net_electric_power_density,
    min_net_electric_power=min_power,
    x0=x0
)

best_parameters = create_reactor_parameters(result.x)
best_results = eval_reactor(best_parameters)

residuals = calc_constraint_residuals(
    best_results,
    min_power
)

print("Optimization successful:", result.success)
print("Message:", result.message)
print("Generations:", result.nit)
print("Objective evaluations:", result.nfev)

print("Best Parameters:", best_parameters)
print("Best Results:", best_results)
print("Constraint Residuals:", residuals)
print("Feasible:", np.all(residuals >= 0))

warm_start_results = [
    {
        "min_power_mw": 1800,
        "seed": 42,
        "parameters": best_parameters,
        "results": best_results,
        "constraint_residuals": residuals,
        "feasible": bool(np.all(residuals >= 0)),
        "success": result.success,
        "message": result.message,
        "generations": result.nit,
        "objective_evaluations": result.nfev
    }
]

df_warm = export_pareto_results(
    warm_start_results,
    "pareto_warm_start.csv"
)

print(df_warm.shape)




x_max_power = np.array([
    9.9773214,
    2.6580351,
    1.9996099,
    0.4418682,
    7.0491025,
    24.9336092,
    5.09691411,
    24.9430604,
    15.3625031,
    0.16227419,
    0.54530132,
    0.51103035
])

x_max_density = np.array([
    4.0103926,
    3.9229873,
    1.7563006,
    0.4337439,
    7.8249837,
    8.2090919,
    15.649107,
    10.6110132,
    5.2559623,
    0.87269463,
    1.92356812,
    1.47207098
])


endpoint_results = []

for x, objective_name, nfev in [
    (x_max_power, "Maximum net power", 11465),
    (x_max_density, "Maximum power density", 10191)
]:
    parameters = create_reactor_parameters(x)
    results = eval_reactor(parameters)
    residuals = calc_constraint_residuals(results, 0.0)

    endpoint_results.append({
        "min_power_mw": 0,
        "seed": 43,
        "parameters": parameters,
        "results": results,
        "constraint_residuals": residuals,
        "feasible": bool(np.all(residuals >= 0)),
        "success": False,
        "message": objective_name,
        "generations": 500,
        "objective_evaluations": nfev
    })

    print(objective_name)
    print("Net power (MW):",
          results.net_electric_power / 1e6)
    print("Power density (kW/m³):",
          results.net_electric_power_density / 1e3)
    print("Feasible:", np.all(residuals >= 0))

df_endpoints = export_pareto_results(
    endpoint_results,
    "pareto_endpoints.csv"
)

print(df_endpoints.shape)


df_sweep = pd.read_csv("pareto_combined.csv")
df_warm = pd.read_csv("pareto_warm_start.csv")
df_endpoints = pd.read_csv("pareto_endpoints.csv")

# Identify the origin of each candidate
df_sweep["source"] = "Randomized sweep"
df_warm["source"] = "Warm start"
df_endpoints["source"] = "Single objective"

df_final = pd.concat(
    [df_sweep, df_warm, df_endpoints],
    ignore_index=True
)

df_final.to_csv("pareto_final_candidates.csv", index=False)

print("Combined dataset:", df_final.shape)
print("Feasible candidates:", df_final["feasible"].sum())
print("Infeasible candidates:", (~df_final["feasible"]).sum())

frontier = filter_nondominated(df_final)

frontier.to_csv(
    "pareto_final_frontier.csv",
    index=False
)

print("Non-dominated candidates:", len(frontier))

print(frontier[
    [
        "source",
        "seed",
        "min_power_mw",
        "net_electric_power",
        "net_electric_power_density"
    ]
].to_string(index=False))

plot_pareto_frontier(df_final)




df = pd.read_csv("pareto_final_candidates.csv")

best, regression = analyze_power_scaling(df)

df = pd.read_csv("pareto_final_candidates.csv")
frontier = pd.read_csv("pareto_final_frontier.csv")

best, regression = analyze_power_scaling(df)

C_theoretical = plot_power_scaling(frontier, best)



frontier = pd.read_csv("pareto_final_frontier.csv")

best_limited, regression_limited = (
    analyze_geometry_limited_scaling(frontier)
)



P_transition, D_transition = calc_theoretical_transition()

print("Transition power (MW):", P_transition / 1e6)

print("Transition density (kW/m³):", D_transition / 1e3)



frontier = pd.read_csv("pareto_final_frontier.csv")

relative_error = analyze_piecewise_error(frontier)

plot_piecewise_scaling(frontier)




frontier = pd.read_csv("pareto_final_frontier.csv")

utilization = calc_constraint_utilization(frontier)

summary = summarize_constraint_utilization(utilization)

print(summary.round(3).to_string())

utilization.to_csv(
    "pareto_constraint_utilization.csv",
    index=False
)

summary.to_csv("pareto_constraint_summary.csv")

plot_constraint_utilization(utilization)
plot_constraint_summary(summary)



frontier = pd.read_csv("pareto_final_frontier.csv")

bound_utilization = calc_bound_utilization(frontier)

bound_summary = summarize_bound_utilization(
    bound_utilization
)

print(bound_summary.round(3).to_string())

bound_utilization.to_csv(
    "pareto_bound_utilization.csv",
    index=False
)

bound_summary.to_csv("pareto_bound_summary.csv")

plot_bound_utilization(bound_utilization)

"""

MAX_FIELD_LEVELS = [4, 5, 6, 7, 8]

for seed in [43, 44]:

    sensitivity_results = magnetic_field_sweep(
        max_field_levels=MAX_FIELD_LEVELS,
        seed=seed
    )

    df = export_sensitivity_results(
        sensitivity_results,
        f"magnetic_field_sensitivity_seed{seed}.csv"
    )

    print(df.shape)

df_combined = pd.concat(
    [
        pd.read_csv(
            f"magnetic_field_sensitivity_seed{seed}.csv"
        )
        for seed in [42, 43, 44]
    ],
    ignore_index=True
)

df_combined.to_csv(
    "magnetic_field_sensitivity_combined.csv",
    index=False
)

print(df_combined.shape)

