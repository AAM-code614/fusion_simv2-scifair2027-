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

"""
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