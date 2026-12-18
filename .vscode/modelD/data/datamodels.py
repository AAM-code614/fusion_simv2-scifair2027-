from dataclasses import dataclass

@dataclass (frozen=True)
class PlasmaGeometry:
    major_radius: float   #r, meters
    minor_radius: float   #a, meters
    elongation: float     #kappa  
    triangularity: float  #delta

@dataclass (frozen=True)
class FusionParameters:
    deuterium_density: float  #n_D, m^-3
    tritium_density: float     #n_T, m^-3
    helium_density: float     #n_He, m^-3
    neon_density: float     #n_Ne, m^-3
    tungsten_density: float     #n_W, m^-3
    ion_temperature: float  #T, keV
    electron_temperature: float  #T_e, keV
    energy_per_reaction: float  #E, ~ 17.6 MeV

@dataclass (frozen=True)
class MagneticFieldParameters:
    magnetic_field_strength: float  #B, Tesla
    plasma_current: float            #I_p, Mega-Amperes
    

@dataclass (frozen=True)
class ConfinementParameters:
    confinement_enhancement_factor: float  #H, dimensionless
    mean_ion_mass: float  #m_i, atomic mass units


@dataclass (frozen = True)
class EngineeringParams:
    effective_neutron_multiplier: float = 1.15
    surface_heat_recovery: float = 0.85
    thermal_efficiency: float = 0.36
    heating_efficiency: float = 0.40
    plant_consumption_fraction: float = 0.15

@dataclass (frozen=True)
class ProfileParameters:
    fuel_edge_fraction: float = 0.6312
    electron_temperature_edge_fraction: float = 0.1076
    ion_temperature_edge_fraction: float = 0.3522


@dataclass (frozen=True)
class ReactorParameters:
    major_radius: float
    aspect_ratio: float
    elongation: float
    triangularity: float
    magnetic_field_strength: float
    plasma_current: float
    avg_fuel_density: float
    avg_ion_temperature: float
    avg_electron_temperature: float
    density_exponent: float
    ion_temperature_exponent: float
    electron_temperature_exponent: float
    

@dataclass (frozen=True)
class ReactorResults:
    plasma_volume: float
    fusion_power: float
    neutron_power: float
    alpha_power: float
    alpha_heating_power: float
    plasma_pressure: float
    stored_energy: float
    beta: float
    normalized_beta: float
    beta_utilization: float
    greenwald_fraction: float
    confinement_time: float
    auxiliary_heating_power: float
    fusion_gain: float
    ignition_margin: float
    q95: float
    neutron_wall_loading: float
    thermal_power: float
    gross_electric_power: float
    recirculating_power: float
    net_electric_power: float
    fusion_to_electric_efficiency: float
    plasma_surface_area: float
    line_electron_density: float
    greenwald_limit: float
    plasma_loss_power: float
    volume_averaged_effective_charge: float
    bremsstrahlung_power: float
    heating_electric_power: float
    other_plant_consumption: float
    net_electric_power_density: float
    recirculating_power_fraction: float
    central_ion_temperature: float
    central_electron_temperature: float