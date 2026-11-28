from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data import datamodels, plasmaprofiles
from physics import plasmageometry, fusionpower
import numpy as np
import matplotlib.pyplot as plt

plasma_geom = datamodels.PlasmaGeometry(
    major_radius=6.2,
    minor_radius=2.0,
    elongation=1.7,
    triangularity=0.45
)
fusion_params = datamodels.FusionParameters(
    deuterium_density = plasmaprofiles.volume_avg(plasmaprofiles.profiles["n_D_m3"].to_numpy(), plasmaprofiles.rho),
    tritium_density = plasmaprofiles.volume_avg(plasmaprofiles.profiles["n_T_m3"].to_numpy(), plasmaprofiles.rho),
    helium_density = plasmaprofiles.volume_avg(plasmaprofiles.profiles["n_He_m3"].to_numpy(), plasmaprofiles.rho),
    neon_density = plasmaprofiles.volume_avg(plasmaprofiles.profiles["n_Ne_m3"].to_numpy(), plasmaprofiles.rho),
    tungsten_density = plasmaprofiles.volume_avg(plasmaprofiles.profiles["n_W_m3"].to_numpy(), plasmaprofiles.rho),
    ion_temperature=plasmaprofiles.volume_avg(plasmaprofiles.profiles["T_i_keV"].to_numpy(), plasmaprofiles.rho),
    electron_temperature=plasmaprofiles.volume_avg(plasmaprofiles.profiles["T_e_keV"].to_numpy(), plasmaprofiles.rho),
    energy_per_reaction=17.6
)

magnetic_field_params = datamodels.MagneticFieldParameters(
    magnetic_field_strength=5.3,
    plasma_current=15.0,
    safety_factor=3.0
)

plasma_volume = plasmageometry.calc_plasma_volume(plasma_geom)
print(f"Plasma Volume: {plasma_volume:.2f} cubic meters")

fusion_power = fusionpower.calc_total_fusion_power(fusion_params, plasma_geom)
fusion_power_MW = fusion_power / 1e6
print(f"Fusion Power: {fusion_power:.2f} Watts")
print(f"Fusion Power: {fusion_power_MW:.2f} MW")

plasma_pressure = plasmageometry.calc_vol_avg_plasma_pressure(fusion_params)
print(f"Volume-Averaged Plasma Pressure: {plasma_pressure:.2f} Pa")

stored_energy = plasmageometry.calc_stored_energy(fusion_params, plasma_geom)
print(f"Stored Energy: {stored_energy:.2e} Joules")

beta = plasmageometry.calc_beta(fusion_params, magnetic_field_params)
print(f"Beta: {beta:.5f}")

norm_beta = plasmageometry.calc_norm_beta(fusion_params, magnetic_field_params, plasma_geom)
print(f"Normalized Beta: {norm_beta:.5f}")
