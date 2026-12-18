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

import numpy as np


result = optimize_reactor(44, maximize_net_electric_power_density)

print("Optimization successful:", result.success)
print("Message:", result.message)
print("Generations:", result.nit)
print("Objective evaluations:", result.nfev)

best_parameters = create_reactor_parameters(result.x)
best_results = eval_reactor(best_parameters)
residuals = calc_constraint_residuals(best_results)

print("Best Parameters:", best_parameters)
print("Best Results:", best_results)
print("Constraint Residuals:", residuals)
print("Feasible:", np.all(residuals >= 0))