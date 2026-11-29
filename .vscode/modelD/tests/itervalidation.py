from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data import datamodels, plasmaprofiles
from physics import plasmageometry, fusionpower, confinement, radiation, stability, neutronics, engineering
import numpy as np
import matplotlib.pyplot as plt

plasma_geom = datamodels.PlasmaGeometry(
    major_radius=6.2,
    minor_radius=2.0,
    elongation=1.7,
    triangularity=0.45
)
fusion_params_vol_avg = datamodels.FusionParameters(
    deuterium_density = plasmaprofiles.volume_avg(plasmaprofiles.profiles["n_D_m3"].to_numpy(), plasmaprofiles.rho),
    tritium_density = plasmaprofiles.volume_avg(plasmaprofiles.profiles["n_T_m3"].to_numpy(), plasmaprofiles.rho),
    helium_density = plasmaprofiles.volume_avg(plasmaprofiles.profiles["n_He_m3"].to_numpy(), plasmaprofiles.rho),
    neon_density = plasmaprofiles.volume_avg(plasmaprofiles.profiles["n_Ne_m3"].to_numpy(), plasmaprofiles.rho),
    tungsten_density = plasmaprofiles.volume_avg(plasmaprofiles.profiles["n_W_m3"].to_numpy(), plasmaprofiles.rho),
    ion_temperature=plasmaprofiles.volume_avg(plasmaprofiles.profiles["T_i_keV"].to_numpy(), plasmaprofiles.rho),
    electron_temperature=plasmaprofiles.volume_avg(plasmaprofiles.profiles["T_e_keV"].to_numpy(), plasmaprofiles.rho),
    energy_per_reaction=17.6
)

fusion_params = datamodels.FusionParameters(
    deuterium_density = plasmaprofiles.profiles["n_D_m3"].to_numpy(),
    tritium_density = plasmaprofiles.profiles["n_T_m3"].to_numpy(),
    helium_density = plasmaprofiles.profiles["n_He_m3"].to_numpy(),
    neon_density = plasmaprofiles.profiles["n_Ne_m3"].to_numpy(),
    tungsten_density = plasmaprofiles.profiles["n_W_m3"].to_numpy(),
    ion_temperature=plasmaprofiles.profiles["T_i_keV"].to_numpy(),
    electron_temperature=plasmaprofiles.profiles["T_e_keV"].to_numpy(),
    energy_per_reaction=17.6
)

magnetic_field_params = datamodels.MagneticFieldParameters(
    magnetic_field_strength=5.3,
    plasma_current=15.0,
    safety_factor=3.0
)

confinement_params = datamodels.ConfinementParameters(
    confinement_enhancement_factor=1.0,
    mean_ion_mass=2.5
)

thermal_power = engineering.calc_thermal_power(datamodels.EngineeringParams, fusion_params, plasma_geom, magnetic_field_params, confinement_params)
print(thermal_power/1e6)
gross_electrical_power = engineering.calc_gross_electric_power(datamodels.EngineeringParams, fusion_params, plasma_geom, magnetic_field_params, confinement_params)
print(gross_electrical_power/1e6)
recirculating_power = engineering.calc_recirculating_power(datamodels.EngineeringParams, fusion_params, plasma_geom, magnetic_field_params, confinement_params)
print(recirculating_power/1e6)
net_electrical_power = engineering.calc_net_electric_power(datamodels.EngineeringParams, fusion_params, plasma_geom, magnetic_field_params, confinement_params)
print(net_electrical_power/1e6)
fusion_to_electric_efficiency = engineering.calc_fusion_to_electric_efficiency(datamodels.EngineeringParams, fusion_params, plasma_geom, magnetic_field_params, confinement_params)
print(fusion_to_electric_efficiency)

