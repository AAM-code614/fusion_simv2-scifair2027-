import scipy as sp
import numpy as np
import pandas as pd
from scipy.integrate import simpson


def volume_avg(variable, rho):
    """
    Calculate the volume average of a variable over the plasma volume.

    Parameters:
    variable (array-like): The variable to be averaged.
    rho (array-like): The normalized radial coordinate.

    Returns:
    float: The volume-averaged value of the variable.
    """
    return simpson(2 * rho * variable, rho)

def line_avg(variable, rho):
    """
    Calculate the line average of a variable over the plasma volume.

    Parameters:
    variable (array-like): The variable to be averaged.
    rho (array-like): The normalized radial coordinate.

    Returns:
    float: The line-averaged value of the variable.
    """
    return simpson(variable, rho)


rho = np.linspace(0, 1, 101)
def generate_parabolic_profiles(rho: np.ndarray, volume_average: float, edge_value: float, exponent: float):
    profile = edge_value + (1 + exponent) * (volume_average - edge_value) * ((1 - (rho ** 2)) ** exponent)
    return profile


