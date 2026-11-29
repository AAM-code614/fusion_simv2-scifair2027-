from data import datamodels, plasmaprofiles
from physics import confinement, fusionpower, neutronics, plasmageometry, radiation, stability

def calc_thermal_power(dataE:datamodels.EngineeringParams, dataF: datamodels.FusionParameters, dataG: datamodels.PlasmaGeometry, dataM: datamodels.MagneticFieldParameters, dataC: datamodels.ConfinementParameters):
    neutron_power = fusionpower.calc_neutron_power(dataF, dataG) * dataE.effective_neutron_multiplier
    radiation_power = confinement.calc_plasma_loss_power(dataF,dataG,dataM,dataC) * 1e6 * dataE.surface_heat_recovery
    thermal_power = neutron_power+radiation_power
    return thermal_power


def calc_gross_electric_power(dataE:datamodels.EngineeringParams, dataF: datamodels.FusionParameters, dataG: datamodels.PlasmaGeometry, dataM: datamodels.MagneticFieldParameters, dataC: datamodels.ConfinementParameters):
    thermal_power = calc_thermal_power(dataE, dataF, dataG, dataM, dataC)
    gross_electrical_power = thermal_power * dataE.thermal_efficiency
    return gross_electrical_power

def calc_recirculating_power(dataE:datamodels.EngineeringParams, dataF: datamodels.FusionParameters, dataG: datamodels.PlasmaGeometry, dataM: datamodels.MagneticFieldParameters, dataC: datamodels.ConfinementParameters):
    recirc_input_power = fusionpower.external_heating_power(dataF, dataG, dataM, dataC) / dataE.heating_efficiency
    misc_power_needs = calc_gross_electric_power(dataE, dataF, dataG, dataM, dataC) * dataE.plant_consumption_fraction
    return recirc_input_power + misc_power_needs

def calc_net_electric_power(dataE:datamodels.EngineeringParams, dataF: datamodels.FusionParameters, dataG: datamodels.PlasmaGeometry, dataM: datamodels.MagneticFieldParameters, dataC: datamodels.ConfinementParameters):
    net_electric_power = calc_gross_electric_power(dataE, dataF, dataG, dataM, dataC) - calc_recirculating_power(dataE, dataF, dataG, dataM, dataC)
    return net_electric_power

def calc_fusion_to_electric_efficiency(dataE:datamodels.EngineeringParams, dataF: datamodels.FusionParameters, dataG: datamodels.PlasmaGeometry, dataM: datamodels.MagneticFieldParameters, dataC: datamodels.ConfinementParameters):
    net_electric_efficiency = calc_net_electric_power(dataE, dataF, dataG, dataM, dataC) / fusionpower.calc_total_fusion_power(dataF, dataG)
    return net_electric_efficiency
