import numpy as np

from data import datamodels, plasmaprofiles

from physics import (
    plasmageometry,
    fusionpower,
    confinement,
    radiation,
    stability,
    neutronics,
    engineering
)


def eval_reactor(inputs: datamodels.ReactorParameters) -> datamodels.ReactorResults:

    # Unpack inputs
    major_radius = inputs.major_radius
    aspect_ratio = inputs.aspect_ratio
    elongation = inputs.elongation
    triangularity = inputs.triangularity
    magnetic_field_strength = inputs.magnetic_field_strength
    plasma_current = inputs.plasma_current
    avg_fuel_density = inputs.avg_fuel_density
    avg_ion_temperature = inputs.avg_ion_temperature
    avg_electron_temperature = inputs.avg_electron_temperature
    density_exponent = inputs.density_exponent
    ion_temperature_exponent = inputs.ion_temperature_exponent
    electron_temperature_exponent = inputs.electron_temperature_exponent
    fuel_edge_fraction = datamodels.ProfileParameters.fuel_edge_fraction
    electron_temperature_edge_fraction = datamodels.ProfileParameters.electron_temperature_edge_fraction
    ion_temperature_edge_fraction = datamodels.ProfileParameters.ion_temperature_edge_fraction
    helium_fraction = 0.020536
    neon_fraction = 0.003589
    tungsten_fraction = 6.82412e-8

    # Generate profiles
    rho = plasmaprofiles.rho
    fuel_density_profile = plasmaprofiles.generate_parabolic_profiles(rho, avg_fuel_density, avg_fuel_density * fuel_edge_fraction, density_exponent)
    electron_temperature_profile = plasmaprofiles.generate_parabolic_profiles(rho, avg_electron_temperature, avg_electron_temperature * electron_temperature_edge_fraction, electron_temperature_exponent)
    ion_temperature_profile = plasmaprofiles.generate_parabolic_profiles(rho, avg_ion_temperature, avg_ion_temperature * ion_temperature_edge_fraction, ion_temperature_exponent)

    deuterium_density_profile = 0.5 * fuel_density_profile
    tritium_density_profile = 0.5 * fuel_density_profile
    helium_density_profile = fuel_density_profile * helium_fraction
    neon_density_profile = fuel_density_profile * neon_fraction
    tungsten_density_profile = fuel_density_profile * tungsten_fraction

    #Create datamodels for fusion parameters, plasma geometry, magnetic field parameters, and confinement parameters
    
    fusion_params = datamodels.FusionParameters(
        deuterium_density=deuterium_density_profile,
        tritium_density=tritium_density_profile,
        helium_density=helium_density_profile,
        neon_density=neon_density_profile,
        tungsten_density=tungsten_density_profile,
        ion_temperature=ion_temperature_profile,
        electron_temperature=electron_temperature_profile,
        energy_per_reaction=17.6  # MeV
    )

    minor_radius = major_radius / aspect_ratio

    plasma_geometry = datamodels.PlasmaGeometry(
        major_radius=major_radius,
        minor_radius=minor_radius,
        elongation=elongation,
        triangularity=triangularity
    )

    magnetic_field_params = datamodels.MagneticFieldParameters(
        magnetic_field_strength=magnetic_field_strength,
        plasma_current=plasma_current
    )

    confinement_params = datamodels.ConfinementParameters(
        confinement_enhancement_factor=1.0,
        mean_ion_mass=2.5
    )

    engineering_params = datamodels.EngineeringParams()

    #Calculate plasma volume and surface area
    plasma_volume = plasmageometry.calc_plasma_volume(plasma_geometry)
    plasma_surface_area = plasmageometry.calc_plasma_surface_area(plasma_geometry)


    #Calculate fusion power, neutron power, alpha power, and alpha heating power
    fusion_power = fusionpower.calc_total_fusion_power(fusion_params, plasma_geometry)
    neutron_power = fusion_power * (14.1 / 17.6)
    alpha_power = fusion_power * (3.5 / 17.6)
    alpha_heating_power = alpha_power

    #Calculate plasma pressure, stored energy, beta, and norm beta
    plasma_pressure = plasmageometry.calc_vol_avg_plasma_pressure(fusion_params)
    stored_energy = plasmageometry.calc_stored_energy(plasma_pressure, plasma_volume)
    beta = plasmageometry.calc_beta(plasma_pressure, magnetic_field_params)
    norm_beta = plasmageometry.calc_norm_beta(beta, magnetic_field_params, plasma_geometry)

    #Calculate confinement and density parameters

    line_electron_density = confinement.calc_line_electron_density(fusion_params)
    greenwald_limit = confinement.calc_greenwald_limit(magnetic_field_params, plasma_geometry)
    greenwald_fraction = confinement.calc_greenwald_fraction(line_electron_density, greenwald_limit)
    confinement_coefficient = confinement.calc_confinement_coefficient(magnetic_field_params, plasma_geometry, confinement_params, line_electron_density)
    plasma_loss_power = confinement.calc_plasma_loss_power(stored_energy, confinement_coefficient)    
    confinement_time = confinement.calc_confinement_time(confinement_coefficient, plasma_loss_power)   

    #calculate radiation parameters

    effective_charge = radiation.calc_effective_charge(fusion_params)
    volume_averaged_effective_charge = plasmaprofiles.volume_avg(effective_charge, plasmaprofiles.rho)
    electron_density = radiation.calc_electron_density(fusion_params)
    total_bremsstrahlung_power = radiation.calc_total_bremsstrahlung(fusion_params, plasma_geometry)

    #calculate plasma power balance/external heating power and fusion gain

    external_heating_power = fusionpower.external_heating_power(plasma_loss_power, alpha_heating_power)
    fusion_gain = fusionpower.calc_fusion_gain(fusion_power, external_heating_power)
    ignition_margin = fusionpower.ignition_margin(alpha_heating_power, plasma_loss_power)

    #calculate stability parameters

    q95 = stability.calc_q95(plasma_geometry, magnetic_field_params)
    beta_utilization = stability.beta_utilization(norm_beta)
    neutron_wall_loading = neutronics.calc_neutron_wall_load(neutron_power, plasma_surface_area)


    #calculate engineering parameters
    thermal_power = engineering.calc_thermal_power(engineering_params, neutron_power, plasma_loss_power)
    gross_electric_power = engineering.calc_gross_electric_power(engineering_params, thermal_power)
    recirc_input_power = engineering.calc_heating_power(engineering_params, external_heating_power)
    misc_power_needs = engineering.calc_other_power_needs(engineering_params, gross_electric_power)
    recirculating_power = engineering.calc_recirculating_power(recirc_input_power, misc_power_needs)
    recirculating_power_fraction = recirculating_power / gross_electric_power
    net_electric_power = engineering.calc_net_electric_power(gross_electric_power, recirculating_power)
    net_electric_power_density = net_electric_power / plasma_volume
    fusion_to_electric_efficiency = engineering.calc_fusion_to_electric_efficiency(net_electric_power, fusion_power)

    central_ion_temperature = ion_temperature_profile[0]
    central_electron_temperature = electron_temperature_profile[0]


    # Create ReactorResults dataclass instance
    results = datamodels.ReactorResults (
        plasma_volume = plasma_volume,
        fusion_power = fusion_power,
        neutron_power = neutron_power,
        alpha_power = alpha_power,
        alpha_heating_power = alpha_heating_power,
        plasma_pressure = plasma_pressure,
        stored_energy = stored_energy,
        beta = beta,
        normalized_beta = norm_beta,
        beta_utilization = beta_utilization,
        greenwald_fraction = greenwald_fraction,
        confinement_time = confinement_time,
        auxiliary_heating_power = external_heating_power,
        fusion_gain = fusion_gain,
        ignition_margin = ignition_margin,
        q95 = q95,
        neutron_wall_loading = neutron_wall_loading,
        thermal_power = thermal_power,
        gross_electric_power = gross_electric_power,
        recirculating_power = recirculating_power,
        net_electric_power = net_electric_power,
        fusion_to_electric_efficiency = fusion_to_electric_efficiency,
        plasma_surface_area = plasma_surface_area,
        line_electron_density = line_electron_density,
        greenwald_limit = greenwald_limit,
        plasma_loss_power = plasma_loss_power,
        volume_averaged_effective_charge = volume_averaged_effective_charge,
        bremsstrahlung_power = total_bremsstrahlung_power,
        heating_electric_power = recirc_input_power,
        other_plant_consumption = misc_power_needs,
        net_electric_power_density = net_electric_power_density,
        recirculating_power_fraction = recirculating_power_fraction,
        central_ion_temperature = central_ion_temperature,
        central_electron_temperature = central_electron_temperature
    )
    return results


