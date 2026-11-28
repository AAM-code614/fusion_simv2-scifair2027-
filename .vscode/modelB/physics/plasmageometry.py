import math
from data import datamodels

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

KEV_to_J = 1.60218e-16  # Conversion factor from keV to Joules

def calc_plasma_pressure(dataF: datamodels.FusionParameters) -> float:
    p = dataF.ion_density * (dataF.ion_temperature + dataF.electron_temperature) * KEV_to_J
    return p


def calc_stored_energy(dataF: datamodels.FusionParameters, dataG: datamodels.PlasmaGeometry) -> float:
    """
    Calculate the stored energy in the plasma based on the given parameters.
    
    Parameters:
    dataF (datamodels.FusionParameters): The fusion parameters including ion density and plasma temperature.
    dataG (datamodels.PlasmaGeometry): The plasma geometry parameters including major radius, minor radius, and elongation.
    
    Returns:
    float: The calculated stored energy in the plasma (in Joules).
    """
    pressure = calc_plasma_pressure(dataF)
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
    pressure = calc_plasma_pressure(dataF)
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

