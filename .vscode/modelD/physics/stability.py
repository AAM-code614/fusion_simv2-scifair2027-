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

    return (
        base_factor
        * elongation_factor
        * triangularity_factor
    )

def beta_utilization(dataF: datamodels.FusionParameters, dataG: datamodels.PlasmaGeometry, dataM: datamodels.MagneticFieldParameters) -> float:
    troyon_limit = 3.0
    beta_utilization = plasmageometry.calc_norm_beta(dataF, dataM, dataG)/troyon_limit
    return beta_utilization


