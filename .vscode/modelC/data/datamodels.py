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
    ion_temperature: float  #T, keV
    electron_temperature: float  #T_e, keV
    energy_per_reaction: float  #E, ~ 17.6 MeV

@dataclass (frozen=True)
class MagneticFieldParameters:
    magnetic_field_strength: float  #B, Tesla
    plasma_current: float            #I_p, Mega-Amperes
    safety_factor: float             #q, dimensionless

