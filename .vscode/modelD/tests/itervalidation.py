from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data import datamodels, plasmaprofiles
from physics import plasmageometry, fusionpower, confinement, radiation, stability, neutronics, engineering
from simulation.simreactor import eval_reactor
import numpy as np
import matplotlib.pyplot as plt
from optimization.constraints import calc_constraint_residuals

inputs = datamodels.ReactorParameters(
    major_radius=6.2,
    aspect_ratio=3.1,
    elongation=1.7,
    triangularity=0.45,
    magnetic_field_strength=5.3,
    plasma_current=15.0,
    avg_fuel_density=8.658872e19,
    avg_ion_temperature=8.99221,
    avg_electron_temperature=10.07234,
    density_exponent=0.860550,
    ion_temperature_exponent=0.6908990899187955,
    electron_temperature_exponent=0.8309752920166166
)

results = eval_reactor(inputs)

print("Plasma Volume (m^3):", results.plasma_volume)
print("Fusion Power (MW):", results.fusion_power / 1e6)
print("Plasma pressure (Pa):", results.plasma_pressure)
print("Stored Energy (MJ):", results.stored_energy / 1e6)
print("Beta:", results.beta)
print("Normalized Beta:", results.normalized_beta)
print("Line Electron Density (m^-2):", results.line_electron_density)
print("Greenwald Fraction:", results.greenwald_fraction)
print("Plasma Loss Power (MW):", results.plasma_loss_power / 1e6)
print("Confinement Time (s):", results.confinement_time)
print("Bremsstrahlung Power (MW):", results.bremsstrahlung_power / 1e6)

constraint_residuals = calc_constraint_residuals(results)
print("Constraint residuals:", constraint_residuals)
print("Feasible:", np.all(constraint_residuals >= 0))