from data import datamodels, plasmaprofiles
from physics import confinement, fusionpower, neutronics, plasmageometry, radiation, stability

def calc_thermal_power(dataE:datamodels.EngineeringParams, neutron_power: float, plasma_loss_power: float) -> float:
    eff_neutron_power = neutron_power * dataE.effective_neutron_multiplier
    radiation_power = plasma_loss_power * dataE.surface_heat_recovery
    thermal_power = eff_neutron_power + radiation_power
    return thermal_power


def calc_gross_electric_power(dataE:datamodels.EngineeringParams, thermal_power: float) -> float:
    gross_electrical_power = thermal_power * dataE.thermal_efficiency
    return gross_electrical_power

def calc_heating_power(dataE:datamodels.EngineeringParams, external_heating_power: float) -> float:
    recirc_input_power = external_heating_power / dataE.heating_efficiency
    return recirc_input_power

def calc_other_power_needs(dataE:datamodels.EngineeringParams, gross_electric_power: float) -> float:
    misc_power_needs = gross_electric_power * dataE.plant_consumption_fraction
    return misc_power_needs

def calc_recirculating_power(recirc_input_power: float, misc_power_needs: float) -> float:
    return recirc_input_power + misc_power_needs

def calc_net_electric_power(gross_electric_power: float, recirculating_power: float) -> float:
    net_electric_power = gross_electric_power - recirculating_power
    return net_electric_power

def calc_fusion_to_electric_efficiency(net_electric_power: float, fusion_power: float) -> float:
    fusion_to_electric_efficiency = net_electric_power / fusion_power
    return fusion_to_electric_efficiency
