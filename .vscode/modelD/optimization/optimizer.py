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

def constraint_function(x):
    parameters = create_reactor_parameters(x)

    results = eval_reactor(parameters)

    return calc_constraint_residuals(results)

reactor_constraints = NonlinearConstraint(
    constraint_function,
    lb=0,
    ub=np.inf
)

iter_candidate = [
    6.2,
    3.1,
    1.7,
    0.45,
    5.3,
    15.0,
    8.658872,
    8.99221,
    10.07234,
    0.86054982,
    0.69089909,
    0.83097529
]

created_parameters = create_reactor_parameters(iter_candidate)

print(created_parameters)

print(constraint_function(iter_candidate))

def objective_function(x, objective):
    parameters = create_reactor_parameters(x)

    results = eval_reactor(parameters)

    return objective(results)

def optimize_reactor(seed, objective = maximize_net_electric_power):

    result = differential_evolution(
        objective_function,
        bounds=REACTOR_BOUNDS,
        args=(objective,),
        constraints=(reactor_constraints,),
        maxiter=500,
        popsize=10,
        tol=0.01,
        seed=seed,
        polish=False,
        disp=True
    )

    return result



