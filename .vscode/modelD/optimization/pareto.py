import numpy as np
from optimization.optimizer import (
    optimize_reactor,
    create_reactor_parameters
)
from optimization.objectives import (
    maximize_net_electric_power_density
)
from optimization.constraints import calc_constraint_residuals
from simulation.simreactor import eval_reactor
from dataclasses import asdict
import pandas as pd


def pareto_sweep(min_power_levels_mw, seed=42):
    pareto_results = []

    for min_power_mw in min_power_levels_mw:
        min_power = min_power_mw * 1e6
        print(f"\nMinimum power: {min_power_mw} MW")

        result = optimize_reactor(
            seed=seed,
            objective=maximize_net_electric_power_density,
            min_net_electric_power=min_power
        )
        best_parameters = create_reactor_parameters(result.x)

        best_results = eval_reactor(best_parameters)

        residuals = calc_constraint_residuals(
            best_results,
            min_power
        )

        feasible = bool(np.all(residuals >= 0))
        pareto_results.append({
            "min_power_mw": min_power_mw,
            "seed": seed,
            "parameters": best_parameters,
            "results": best_results,
            "constraint_residuals": residuals,
            "feasible": feasible,
            "success": result.success,
            "message": result.message,
            "generations": result.nit,
            "objective_evaluations": result.nfev
        })

    return pareto_results


def export_pareto_results(pareto_results, filename):
    rows = []

    for entry in pareto_results:
        row = {
            "min_power_mw": entry["min_power_mw"],
            "seed": entry["seed"],
            "feasible": entry["feasible"],
            "success": entry["success"],
            "message": entry["message"],
            "generations": entry["generations"],
            "objective_evaluations": entry["objective_evaluations"]
        }

        row.update(asdict(entry["parameters"]))
        row.update(asdict(entry["results"]))


        constraint_names = [
            "greenwald_residual",
            "normalized_beta_residual",
            "q95_residual",
            "wall_loading_residual",
            "ion_temperature_residual",
            "electron_temperature_residual",
            "auxiliary_heating_residual",
            "net_electric_power_residual"
        ]

        row.update(dict(zip(
            constraint_names,
            entry["constraint_residuals"]
        )))

        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_csv(filename, index=False)
    return df