from data import datamodels, plasmaprofiles
from physics import plasmageometry
import numpy as np

def calc_electron_density(dataF: datamodels.FusionParameters) -> np.ndarray:
     electron_density = dataF.deuterium_density + dataF.tritium_density + 2*dataF.helium_density + 10 * dataF.neon_density + (74*dataF.tungsten_density)
     return electron_density

def calc_effective_charge(dataF: datamodels.FusionParameters) -> np.ndarray:

    effective_charge = (dataF.deuterium_density + dataF.tritium_density + 4*dataF.helium_density + 100 * dataF.neon_density + ((74**2)*dataF.tungsten_density))/calc_electron_density(dataF)
    return effective_charge

def calc_local_bremsstrahlung(dataF: datamodels.FusionParameters) -> np.ndarray:
    local_bremsstrahlung = 5.35e-37 * calc_effective_charge(dataF) * (calc_electron_density(dataF)**2) * (dataF.electron_temperature ** 0.5)
    return local_bremsstrahlung

def calc_total_bremsstrahlung(dataF: datamodels.FusionParameters, dataG: datamodels.PlasmaGeometry) -> float:
    local_bremsstrahlung = calc_local_bremsstrahlung(dataF)
    return plasmaprofiles.volume_avg(local_bremsstrahlung, plasmaprofiles.rho) * plasmageometry.calc_plasma_volume(dataG)

