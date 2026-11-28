import scipy as sp
import numpy as np
import pandas as pd
from scipy.integrate import trapezoid

profiles = pd.read_csv("iter_profiles.csv")

rho = profiles["rho_t"].to_numpy()

def volume_avg(variable, rho):
    """
    Calculate the volume average of a variable over the plasma volume.

    Parameters:
    variable (array-like): The variable to be averaged.
    rho (array-like): The normalized radial coordinate.

    Returns:
    float: The volume-averaged value of the variable.
    """
    return trapezoid(2 * rho * variable, rho)

