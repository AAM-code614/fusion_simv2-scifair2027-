import numpy as np

from optimization.optimizer import (
    optimize_reactor,
    create_reactor_parameters
)
from optimization.bounds import get_magnetic_field_bounds
from optimization.objectives import (
    maximize_net_electric_power_density
)
from optimization.constraints import calc_constraint_residuals
from simulation.simreactor import eval_reactor
from dataclasses import asdict
import pandas as pd

def magnetic_field_sweep(max_field_levels, seed=42):

    sensitivity_results = []

    for max_field in max_field_levels:

        print(f"\nMaximum magnetic field: {max_field} T")

        bounds = get_magnetic_field_bounds(max_field)

        result = optimize_reactor(
            seed=seed,
            objective=maximize_net_electric_power_density,
            min_net_electric_power= 0.0,
            bounds=bounds
        )

        parameters = create_reactor_parameters(result.x)
        results = eval_reactor(parameters)

        residuals = calc_constraint_residuals(results, 0.0)

        feasible = bool(np.all(residuals >= 0))

        sensitivity_results.append({
            "max_magnetic_field": max_field,
            "seed": seed,
            "parameters": parameters,
            "results": results,
            "constraint_residuals": residuals,
            "feasible": feasible,
            "success": result.success,
            "message": result.message,
            "generations": result.nit,
            "objective_evaluations": result.nfev
        })

    return sensitivity_results


def export_sensitivity_results(sensitivity_results, filename):

    rows = []

    for entry in sensitivity_results:

        row = {
            key: value
            for key, value in entry.items()
            if key not in [
                "parameters",
                "results",
                "constraint_residuals"
            ]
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