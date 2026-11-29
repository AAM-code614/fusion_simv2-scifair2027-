import math
from data import datamodels, plasmaprofiles
import numpy as np

def calc_plasma_volume(data: datamodels.PlasmaGeometry) -> float:
    """
    Calculate the plasma volume based on the given parameters.
    
    Parameters:
    major_radius (float): The major radius of the plasma (in meters).
    minor_radius (float): The minor radius of the plasma (in meters).
    elongation (float): The elongation of the plasma.
    
    Returns:
    float: The calculated plasma volume (in cubic meters).
    """
    return (2 * math.pi**2 
    *data.major_radius 
    *data.minor_radius**2 
    *data.elongation)

def calc_plasma_perimeter(dataG: datamodels.PlasmaGeometry) -> float:
    h = (((dataG.minor_radius - (dataG.minor_radius*dataG.elongation))/(dataG.minor_radius + (dataG.minor_radius*dataG.elongation))) ** 2)
    perimeter = (math.pi) * (dataG.minor_radius + (dataG.minor_radius*dataG.elongation)) * (1 + (3*h)/(10+math.sqrt(4-3*h)))
    return perimeter

def calc_plasma_surface_area(dataG: datamodels.PlasmaGeometry) -> float:
    surface_area = 2 * math.pi * dataG.major_radius * calc_plasma_perimeter(dataG)
    return surface_area




KEV_to_J = 1.60218e-16  # Conversion factor from keV to Joules

def calc_plasma_pressure(dataF: datamodels.FusionParameters) -> float:
    ion_density = dataF.deuterium_density + dataF.tritium_density + dataF.helium_density + dataF.neon_density + dataF.tungsten_density
    electron_density = dataF.deuterium_density + dataF.tritium_density + 2 * dataF.helium_density + 10 * dataF.neon_density + 74 * dataF.tungsten_density
    p = (ion_density * dataF.ion_temperature + electron_density * dataF.electron_temperature) * KEV_to_J
    return p


def calc_radial_plasma_pressure(dataF: datamodels.FusionParameters) -> np.ndarray:

    tritium_density = plasmaprofiles.profiles["n_T_m3"].to_numpy()
    deuterium_density = plasmaprofiles.profiles["n_D_m3"].to_numpy()
    helium_density = plasmaprofiles.profiles["n_He_m3"].to_numpy()
    neon_density = plasmaprofiles.profiles["n_Ne_m3"].to_numpy()
    tungsten_density = plasmaprofiles.profiles["n_W_m3"].to_numpy()
    ion_temperature = plasmaprofiles.profiles["T_i_keV"].to_numpy()
    electron_temperature = plasmaprofiles.profiles["T_e_keV"].to_numpy()

    plasma_pressures = []

    for n_D, n_T, n_He, n_Ne, n_W, T_i, T_e in zip(deuterium_density, tritium_density, helium_density, neon_density, tungsten_density, ion_temperature, electron_temperature):
        fusion_params_at_rho = datamodels.FusionParameters(
            deuterium_density=n_D,
            tritium_density=n_T,
            helium_density=n_He,
            neon_density=n_Ne,
            tungsten_density=n_W,
            ion_temperature=T_i,
            electron_temperature=T_e,
            energy_per_reaction=dataF.energy_per_reaction
        )
        plasma_pressure = calc_plasma_pressure(fusion_params_at_rho)
        plasma_pressures.append(plasma_pressure)
    return np.array(plasma_pressures)

def calc_vol_avg_plasma_pressure(dataF: datamodels.FusionParameters) -> float:
    radial_pressures = calc_radial_plasma_pressure(dataF)
    total_pressure = plasmaprofiles.volume_avg(radial_pressures, plasmaprofiles.rho)
    return total_pressure


        




def calc_stored_energy(dataF: datamodels.FusionParameters, dataG: datamodels.PlasmaGeometry) -> float:
    """
    Calculate the stored energy in the plasma based on the given parameters.
    
    Parameters:
    dataF (datamodels.FusionParameters): The fusion parameters including ion density and plasma temperature.
    dataG (datamodels.PlasmaGeometry): The plasma geometry parameters including major radius, minor radius, and elongation.
    
    Returns:
    float: The calculated stored energy in the plasma (in Joules).
    """
    pressure = calc_vol_avg_plasma_pressure(dataF)
    volume = calc_plasma_volume(dataG)
    stored_energy = pressure * volume * 1.5
    return stored_energy

def calc_beta(dataF: datamodels.FusionParameters, dataM: datamodels.MagneticFieldParameters) -> float:
    """
    Calculate the beta value based on the given parameters.
    
    Parameters:
    dataF (datamodels.FusionParameters): The fusion parameters including ion density and plasma temperature.
    dataM (datamodels.MagneticFieldParameters): The magnetic field parameters including magnetic field strength.
    
    Returns:
    float: The calculated beta value (dimensionless).
    """
    pressure = calc_vol_avg_plasma_pressure(dataF)
    magnetic_pressure = (dataM.magnetic_field_strength**2) / (2 * 4 * math.pi * 1e-7)
    beta = pressure / magnetic_pressure
    return beta

def calc_norm_beta(dataF: datamodels.FusionParameters, dataM: datamodels.MagneticFieldParameters, dataG: datamodels.PlasmaGeometry) -> float:
    """
    Calculate the normalized beta value based on the given parameters.
    
    Parameters:
    dataF (datamodels.FusionParameters): The fusion parameters including ion density and plasma temperature.
    dataM (datamodels.MagneticFieldParameters): The magnetic field parameters including magnetic field strength and plasma current.
    dataG (datamodels.PlasmaGeometry): The plasma geometry parameters.
    
    Returns:
    float: The calculated normalized beta value (dimensionless).
    """
    beta = calc_beta(dataF, dataM)
    norm_beta = (beta * 100 * dataG.minor_radius * dataM.magnetic_field_strength) / dataM.plasma_current
    return norm_beta

