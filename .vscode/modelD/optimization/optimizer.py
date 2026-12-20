from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data.datamodels import ReactorParameters
from optimization.bounds import REACTOR_BOUNDS

from scipy.optimize import NonlinearConstraint
from scipy.optimize import differential_evolution
from simulation.simreactor import eval_reactor
from optimization.constraints import calc_constraint_residuals
import numpy as np
from optimization.objectives import maximize_net_electric_power, maximize_fusion_to_electric_efficiency, maximize_net_electric_power_density


def create_reactor_parameters(x):
    values = list(x)
    values[6] *= 1e19

    return ReactorParameters(*values)

def constraint_function(x, min_net_electric_power = 0.0):
    parameters = create_reactor_parameters(x)

    results = eval_reactor(parameters)

    return calc_constraint_residuals(results, min_net_electric_power)



def objective_function(x, objective):
    parameters = create_reactor_parameters(x)

    results = eval_reactor(parameters)

    return objective(results)

def optimize_reactor(seed, objective = maximize_net_electric_power, min_net_electric_power = 0.0, x0 = None, bounds = None):

    if bounds is None:
        bounds = REACTOR_BOUNDS

    reactor_constraints = NonlinearConstraint(
        lambda x: constraint_function(
            x, min_net_electric_power
        ),
        lb=0,
        ub=np.inf
    )


    result = differential_evolution(
        objective_function,
        bounds=bounds,
        args=(objective,),
        constraints=(reactor_constraints,),
        maxiter=1000,
        popsize=10,
        tol=0.01,
        seed=seed,
        polish=False,
        disp=True,
        x0=x0
    )

    return result



