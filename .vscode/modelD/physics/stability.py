from data import datamodels, plasmaprofiles
from physics import confinement, fusionpower, plasmageometry, radiation
import math


def calc_q95(
    dataG: datamodels.PlasmaGeometry,
    dataM: datamodels.MagneticFieldParameters
) -> float:

    kappa = dataG.elongation
    delta = dataG.triangularity

    base_factor = (
        4.1 * dataG.minor_radius**2
        * dataM.magnetic_field_strength
        / (dataG.major_radius * dataM.plasma_current)
    )

    elongation_factor = (
        1 + 1.2 * (kappa - 1)
        + 0.56 * (kappa - 1)**2
    )

    triangularity_factor = (
        1 + 0.09 * delta + 0.16 * delta**2
    )
    inverse_aspect_ratio = dataG.minor_radius / dataG.major_radius
    inverse_aspect_ratio_factor = (1+0.45*delta*inverse_aspect_ratio)/(1-0.74*inverse_aspect_ratio)

    return (
        base_factor
        * elongation_factor
        * triangularity_factor
        * inverse_aspect_ratio_factor
    )

def beta_utilization(norm_beta: float, troyon_limit: float = 3.0) -> float:
    beta_utilization = norm_beta / troyon_limit
    return beta_utilization


