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
    safety_factor: float             #q, dimensionless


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

    

