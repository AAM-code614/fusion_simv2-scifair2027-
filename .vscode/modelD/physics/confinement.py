from data import datamodels, plasmaprofiles
import physics
import numpy as np

def calc_line_electron_density(dataF: datamodels.FusionParameters) -> float:
    
    electron_density = dataF.deuterium_density + dataF.tritium_density + 2 * dataF.helium_density + 10 * dataF.neon_density + 74 * dataF.tungsten_density

    line_electron_density = plasmaprofiles.line_avg(electron_density, plasmaprofiles.rho)
    return line_electron_density


def calc_greenwald_limit(dataM: datamodels.MagneticFieldParameters, dataG: datamodels.PlasmaGeometry) -> float:
    """
    Calculate the Greenwald density limit for a tokamak plasma.

    Parameters:
    dataM (datamodels.MagneticFieldParameters): The magnetic field parameters including plasma current.
    dataG (datamodels.PlasmaGeometry): The plasma geometry parameters including major radius, minor radius, and elongation.

    Returns:
    float: The calculated Greenwald density limit (in m^-3).
    """
    I_p = dataM.plasma_current  # Plasma current in MA
    a = dataG.minor_radius      # Minor radius in meters
    n_G = I_p / (np.pi * a**2)  # Greenwald limit in 10^20 m^-3
    return n_G * 1e20  # Convert to m^-3

def calc_greenwald_fraction(dataF: datamodels.FusionParameters, dataM: datamodels.MagneticFieldParameters, dataG: datamodels.PlasmaGeometry) -> float:
    """
    Calculate the fraction of the Greenwald density limit for a tokamak plasma.

    Parameters:
    dataF (datamodels.FusionParameters): The fusion parameters including electron density.
    dataM (datamodels.MagneticFieldParameters): The magnetic field parameters including plasma current.
    dataG (datamodels.PlasmaGeometry): The plasma geometry parameters including major radius, minor radius, and elongation.

    Returns:
    float: The calculated fraction of the Greenwald density limit (dimensionless).
    """
    n_e = calc_line_electron_density(dataF)  # Electron density in m^-3
    n_G = calc_greenwald_limit(dataM, dataG)  # Greenwald limit in m^-3
    return n_e / n_G  # Fraction of Greenwald limit



def calc_confinement_coefficient(dataF: datamodels.FusionParameters, 
                                 dataM: datamodels.MagneticFieldParameters, 
                                 dataG: datamodels.PlasmaGeometry, 
                                 dataC: datamodels.ConfinementParameters) -> float:
    confinement_coefficient = 0.0562 * (dataC.confinement_enhancement_factor) * (dataM.plasma_current**0.93) * (dataM.magnetic_field_strength ** 0.15) * ((calc_line_electron_density(dataF)/1e19) ** 0.41) * (dataG.major_radius ** 1.97) * (dataG.elongation ** 0.78) * (dataC.mean_ion_mass ** 0.19) * ((dataG.minor_radius/dataG.major_radius) ** 0.58)
    return confinement_coefficient

def calc_plasma_loss_power(dataF: datamodels.FusionParameters,dataG: datamodels.PlasmaGeometry, dataM: datamodels.MagneticFieldParameters, dataC: datamodels.ConfinementParameters) -> float:  #MEGAWATTS


    stored_energy = physics.plasmageometry.calc_stored_energy(dataF, dataG) / 1e6
    confinement_coefficient = calc_confinement_coefficient(dataF, dataM, dataG, dataC)
    loss_power = (stored_energy / confinement_coefficient) ** (1/0.31)
    return loss_power

def calc_confinement_time(dataF: datamodels.FusionParameters, dataG: datamodels.PlasmaGeometry, dataM: datamodels.MagneticFieldParameters, dataC: datamodels.ConfinementParameters) -> float:
    confinement_coefficient = calc_confinement_coefficient(dataF, dataM, dataG, dataC)
    loss_power = calc_plasma_loss_power(dataF, dataG, dataM, dataC)
    confinement_time = confinement_coefficient * (loss_power ** -0.69)
    return confinement_time

