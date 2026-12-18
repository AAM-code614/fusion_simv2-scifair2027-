from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


from data import plasmaprofiles
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import minimize_scalar
from fusion_neutron_utils import reactivity

profiles = pd.read_csv('iter_profiles.csv')


#REFERENCE ITER PROFILES
rho = profiles["rho_t"].to_numpy()

fuel_density = (
    profiles["n_D_m3"].to_numpy()
    + profiles["n_T_m3"].to_numpy()
)

ion_temperature = profiles["T_i_keV"].to_numpy()

electron_temperature = profiles["T_e_keV"].to_numpy()

avg_fuel_density = plasmaprofiles.volume_avg(
    fuel_density, rho
)

avg_ion_temperature = plasmaprofiles.volume_avg(
    ion_temperature, rho
)

avg_electron_temperature = plasmaprofiles.volume_avg(
    electron_temperature, rho
)

edge_fuel_density = fuel_density[-1]
edge_ion_temperature = ion_temperature[-1]
edge_electron_temperature = electron_temperature[-1]

print("Central Value Fuel Density (m^-3):", fuel_density[0])
print("Central Value Ion Temperature (keV):", ion_temperature[0])
print("Central Value Electron Temperature (keV):", electron_temperature[0])
print("Volume-Averaged Fuel Density (m^-3):", avg_fuel_density)
print("Volume-Averaged Ion Temperature (keV):", avg_ion_temperature)
print("Volume-Averaged Electron Temperature (keV):", avg_electron_temperature)
print("Edge Value Fuel Density (m^-3):", edge_fuel_density)
print("Edge Value Ion Temperature (keV):", edge_ion_temperature)
print("Edge Value Electron Temperature (keV):", edge_electron_temperature)
print("Edge fraction Fuel Density:", edge_fuel_density / avg_fuel_density)
print("Edge fraction Ion Temperature:", edge_ion_temperature / avg_ion_temperature)
print("Edge fraction Electron Temperature:", edge_electron_temperature / avg_electron_temperature)

assumed_density_exponent = 0.5
assumed_ion_temperature_exponent = 1.0
assumed_electron_temperature_exponent = 1.0

assumed_fuel_density_profile = plasmaprofiles.generate_parabolic_profiles(rho, avg_fuel_density, edge_fuel_density, assumed_density_exponent)
assumed_ion_temperature_profile = plasmaprofiles.generate_parabolic_profiles(rho, avg_ion_temperature, edge_ion_temperature, assumed_ion_temperature_exponent)
assumed_electron_temperature_profile = plasmaprofiles.generate_parabolic_profiles(rho, avg_electron_temperature, edge_electron_temperature, assumed_electron_temperature_exponent)

print("Central Value Fuel Density (m^-3):", assumed_fuel_density_profile[0])
print("Central Value Ion Temperature (keV):", assumed_ion_temperature_profile[0])
print("Central Value Electron Temperature (keV):", assumed_electron_temperature_profile[0])
print("Volume-Averaged Fuel Density (m^-3):", plasmaprofiles.volume_avg(assumed_fuel_density_profile, rho))
print("Volume-Averaged Ion Temperature (keV):", plasmaprofiles.volume_avg(assumed_ion_temperature_profile, rho))
print("Volume-Averaged Electron Temperature (keV):", plasmaprofiles.volume_avg(assumed_electron_temperature_profile, rho))
print("Edge Value Fuel Density (m^-3):", edge_fuel_density)
print("Edge Value Ion Temperature (keV):", edge_ion_temperature)
print("Edge Value Electron Temperature (keV):", edge_electron_temperature)
print("Edge fraction Fuel Density:", edge_fuel_density / avg_fuel_density)
print("Edge fraction Ion Temperature:", edge_ion_temperature / avg_ion_temperature)
print("Edge fraction Electron Temperature:", edge_electron_temperature / avg_electron_temperature)


"""


"""

def calc_nrmse(reference_profile, generated_profile, volume_average):
    residuals = generated_profile - reference_profile

    mse = np.mean(residuals**2)

    rmse = np.sqrt(mse)

    nrmse = rmse / volume_average

    return nrmse


def calc_volume_weighted_nrmse(
    reference_profile,
    generated_profile,
    volume_average,
    rho
):
    residuals = generated_profile - reference_profile

    mse = plasmaprofiles.volume_avg(
        residuals**2, rho
    )

    rmse = np.sqrt(mse)

    nrmse = rmse / volume_average

    return nrmse
assumed_density_nrmse = calc_nrmse(
    fuel_density,
    assumed_fuel_density_profile,
    avg_fuel_density
)

print("Assumed density NRMSE:", assumed_density_nrmse)

assumed_ion_temperature_nrmse = calc_nrmse(
    ion_temperature,
    assumed_ion_temperature_profile,
    avg_ion_temperature
)

print("Assumed ion temperature NRMSE:", assumed_ion_temperature_nrmse)

assumed_electron_temperature_nrmse = calc_nrmse(
    electron_temperature,
    assumed_electron_temperature_profile,
    avg_electron_temperature
)

print("Assumed electron temperature NRMSE:", assumed_electron_temperature_nrmse)

def profile_error(
    exponent,
    rho,
    reference_profile,
    volume_average,
    edge_value
):
    generated_profile = plasmaprofiles.generate_parabolic_profiles(
        rho,
        volume_average,
        edge_value,
        exponent
    )

    nrmse = calc_nrmse(
        reference_profile,
        generated_profile,
        volume_average
    )

    return nrmse**2

def weighted_profile_error(
    exponent,
    rho,
    reference_profile,
    volume_average,
    edge_value
):
    generated_profile = plasmaprofiles.generate_parabolic_profiles(
        rho,
        volume_average,
        edge_value,
        exponent
    )

    nrmse = calc_volume_weighted_nrmse(
        reference_profile,
        generated_profile,
        volume_average,
        rho
    )

    return nrmse**2



def fit_profile(
    rho,
    reference_profile,
    volume_average,
    edge_value,
    objective_function=profile_error
):
    result = minimize_scalar(
        objective_function,
        bounds=(0.01, 5.0),
        args=(
            rho,
            reference_profile,
            volume_average,
            edge_value
        ),
        method="bounded"
    )

    if not result.success:
        raise RuntimeError(result.message)

    return result.x

fitted_density_exponent = fit_profile(
    rho,
    fuel_density,
    avg_fuel_density,
    edge_fuel_density
)
print("Fitted Density Exponent:", fitted_density_exponent)
fitted_ion_temperature_exponent = fit_profile(
    rho,
    ion_temperature,
    avg_ion_temperature,
    edge_ion_temperature
)
print("Fitted Ion Temperature Exponent:", fitted_ion_temperature_exponent)
fitted_electron_temperature_exponent = fit_profile(
    rho,
    electron_temperature,
    avg_electron_temperature,
    edge_electron_temperature
)
print("Fitted Electron Temperature Exponent:", fitted_electron_temperature_exponent)

fitted_fuel_density = plasmaprofiles.generate_parabolic_profiles(
    rho,
    avg_fuel_density,
    edge_fuel_density,
    fitted_density_exponent
)

fitted_ion_temperature = plasmaprofiles.generate_parabolic_profiles(
    rho,
    avg_ion_temperature,
    edge_ion_temperature,
    fitted_ion_temperature_exponent
)

fitted_electron_temperature = plasmaprofiles.generate_parabolic_profiles(
    rho,
    avg_electron_temperature,
    edge_electron_temperature,
    fitted_electron_temperature_exponent
)

fitted_density_nrmse = calc_nrmse(
    fuel_density,
    fitted_fuel_density,
    avg_fuel_density
)
print("Fitted density NRMSE:", fitted_density_nrmse)
fitted_ion_temperature_nrmse = calc_nrmse(
    ion_temperature,
    fitted_ion_temperature,
    avg_ion_temperature
)
print("Fitted ion temperature NRMSE:", fitted_ion_temperature_nrmse)
fitted_electron_temperature_nrmse = calc_nrmse(
    electron_temperature,
    fitted_electron_temperature,
    avg_electron_temperature
)
print("Fitted electron temperature NRMSE:", fitted_electron_temperature_nrmse)
plt.figure()

plt.plot(
    rho,
    fuel_density / 1e19,
    label="Digitized ITER"
)

plt.plot(
    rho,
    assumed_fuel_density_profile / 1e19,
    label="Assumed Profile",
    linestyle="--"
)

plt.plot(
    rho,
    fitted_fuel_density / 1e19,
    label="Fitted Profile",
    linestyle=":"
)

plt.xlabel("Normalized Radial Coordinate")
plt.ylabel("Fuel Density ($10^{19}$ m$^{-3}$)")
plt.title("Fuel Density Profile Comparison")
plt.legend()
plt.grid()


plt.figure()

plt.plot(
    rho,
    ion_temperature / 1e19,
    label="Digitized ITER"
)

plt.plot(
    rho,
    assumed_ion_temperature_profile / 1e19,
    label="Assumed Profile",
    linestyle="--"
)

plt.plot(
    rho,
    fitted_ion_temperature / 1e19,
    label="Fitted Profile",
    linestyle=":"
)

plt.xlabel("Normalized Radial Coordinate")
plt.ylabel("Ion Temperature ($10^{19}$ m$^{-3}$)")
plt.title("Ion Temperature Profile Comparison")
plt.legend()
plt.grid()

plt.figure()

plt.plot(
    rho,
    electron_temperature / 1e19,
    label="Digitized ITER"
)

plt.plot(
    rho,
    assumed_electron_temperature_profile / 1e19,
    label="Assumed Profile",
    linestyle="--"
)

plt.plot(
    rho,
    fitted_electron_temperature / 1e19,
    label="Fitted Profile",
    linestyle=":"
)

plt.xlabel("Normalized Radial Coordinate")
plt.ylabel("Electron Temperature ($10^{19}$ m$^{-3}$)")
plt.title("Electron Temperature Profile Comparison")
plt.legend()
plt.grid()

plt.show()



weighted_fitted_density_exponent = fit_profile(
    rho,
    fuel_density,
    avg_fuel_density,
    edge_fuel_density,
    objective_function=weighted_profile_error
)

print("Weighted Fitted Density Exponent:", weighted_fitted_density_exponent)

weighted_fitted_fuel_density = (
    plasmaprofiles.generate_parabolic_profiles(
        rho,
        avg_fuel_density,
        edge_fuel_density,
        weighted_fitted_density_exponent
    )
)


weighted_density_nrmse = calc_nrmse(
    fuel_density,
    weighted_fitted_fuel_density,
    avg_fuel_density
)
print("Weighted Fitted density NRMSE:", weighted_density_nrmse)
weighted_density_weighted_nrmse = calc_volume_weighted_nrmse(
    fuel_density,
    weighted_fitted_fuel_density,
    avg_fuel_density,
    rho
)
print("Weighted Fitted density Volume-Weighted NRMSE:", weighted_density_weighted_nrmse)
weighted_fitted_ion_temperature_exponent = fit_profile(
    rho,
    ion_temperature,
    avg_ion_temperature,
    edge_ion_temperature,
    objective_function=weighted_profile_error
)
print("Weighted Fitted Ion Temperature Exponent:", weighted_fitted_ion_temperature_exponent)
weighted_fitted_ion_temperature = plasmaprofiles.generate_parabolic_profiles(
    rho,
    avg_ion_temperature,
    edge_ion_temperature,
    weighted_fitted_ion_temperature_exponent
)

weighted_ion_temperature_nrmse = calc_nrmse(
    ion_temperature,
    weighted_fitted_ion_temperature,
    avg_ion_temperature
)
print("Weighted Fitted ion temperature NRMSE:", weighted_ion_temperature_nrmse)
weighted_ion_temperature_weighted_nrmse = calc_volume_weighted_nrmse(
    ion_temperature,
    weighted_fitted_ion_temperature,
    avg_ion_temperature,
    rho
)
print("Weighted Fitted ion temperature Volume-Weighted NRMSE:", weighted_ion_temperature_weighted_nrmse)

weighted_electron_temperature_exponent = fit_profile(
    rho,
    electron_temperature,
    avg_electron_temperature,
    edge_electron_temperature,
    objective_function=weighted_profile_error
)
print("Weighted Fitted Electron Temperature Exponent:", weighted_electron_temperature_exponent)
weighted_fitted_electron_temperature = plasmaprofiles.generate_parabolic_profiles(
    rho,
    avg_electron_temperature,
    edge_electron_temperature,
    weighted_electron_temperature_exponent
)
weighted_electron_temperature_nrmse = calc_nrmse(
    electron_temperature,
    weighted_fitted_electron_temperature,
    avg_electron_temperature
)
print("Weighted Fitted electron temperature NRMSE:", weighted_electron_temperature_nrmse)
weighted_electron_temperature_weighted_nrmse = calc_volume_weighted_nrmse(
    electron_temperature,
    weighted_fitted_electron_temperature,
    avg_electron_temperature,
    rho
)
print("Weighted Fitted electron temperature Volume-Weighted NRMSE:", weighted_electron_temperature_weighted_nrmse)

def calc_fusion_power_density(fuel_density, ion_temperature):

    deuterium_density = 0.5 * fuel_density
    tritium_density = 0.5 * fuel_density

    energy_per_reaction = 17.6 * 1.602176634e-13

    fusion_power_density = np.zeros(len(fuel_density))

    for i in range(len(fuel_density)):

        local_reactivity = reactivity(
            ion_temperature[i],
            temperature_units="keV",
            reactivity_units="m^3/s",
            reaction="D+T=n+a",
            equation="Bosch-Hale"
        )

        fusion_power_density[i] = (
            deuterium_density[i]
            * tritium_density[i]
            * local_reactivity
            * energy_per_reaction
        )

    return fusion_power_density

reference_fusion_power_density = calc_fusion_power_density(
    fuel_density,
    ion_temperature
)

assumed_fusion_power_density = calc_fusion_power_density(
    assumed_fuel_density_profile,
    assumed_ion_temperature_profile
)

fitted_fusion_power_density = calc_fusion_power_density(
    fitted_fuel_density,
    fitted_ion_temperature
)

weighted_fitted_fusion_power_density = calc_fusion_power_density(
    weighted_fitted_fuel_density,
    weighted_fitted_ion_temperature
)

plt.figure()

plt.plot(
    rho,
    reference_fusion_power_density / 1e6,
    label="Digitized ITER (50:50 D-T)"
)

plt.plot(
    rho,
    assumed_fusion_power_density / 1e6,
    label="Assumed Profile",
    linestyle="--"
)

plt.plot(
    rho,
    fitted_fusion_power_density / 1e6,
    label="Fitted Profile",
    linestyle=":"
)

plt.plot(
    rho,
    weighted_fitted_fusion_power_density / 1e6,
    label="Weighted Fitted Profile",
    linestyle="-."
)

plt.xlabel("Normalized Radial Coordinate")
plt.ylabel("Fusion Power Density (MW/m³)")
plt.title("Radial Fusion Power Density Comparison")
plt.legend()
plt.grid()
plt.show()


plasma_volume = 832.2050430998547

reference_fusion_power = (
    plasmaprofiles.volume_avg(
        reference_fusion_power_density, rho
    )
    * plasma_volume
)

print(
    "Reference Fusion Power (MW):",
    reference_fusion_power / 1e6
)

assumed_fusion_power = (
    plasmaprofiles.volume_avg(
        assumed_fusion_power_density, rho
    )
    * plasma_volume
)

print(
    "Assumed Fusion Power (MW):",
    assumed_fusion_power / 1e6
)

fitted_fusion_power = (
    plasmaprofiles.volume_avg(
        fitted_fusion_power_density, rho
    )
    * plasma_volume
)

print(
    "Fitted Fusion Power (MW):",
    fitted_fusion_power / 1e6
)

weighted_fitted_fusion_power = (
    plasmaprofiles.volume_avg(
        weighted_fitted_fusion_power_density, rho
    )
    * plasma_volume
)
print(
    "Weighted Fitted Fusion Power (MW):",
    weighted_fitted_fusion_power / 1e6
)

reference_fusion_integrand = (
    2 * rho * reference_fusion_power_density
)

assumed_fusion_integrand = (
    2 * rho * assumed_fusion_power_density)

fitted_fusion_integrand = (
    2 * rho * fitted_fusion_power_density
)

weighted_fitted_fusion_integrand = (
    2 * rho * weighted_fitted_fusion_power_density
)

plt.figure()

plt.plot(
    rho,
    reference_fusion_integrand / 1e6,
    label="Digitized ITER (50:50 D-T)"
)

plt.plot(
    rho,
    assumed_fusion_integrand / 1e6,
    label="Assumed Profile",
    linestyle="--"
)

plt.plot(
    rho,
    fitted_fusion_integrand / 1e6,
    label="Fitted Profile",
    linestyle=":"
)

plt.plot(
    rho,
    weighted_fitted_fusion_integrand / 1e6,
    label="Weighted Fitted Profile",
    linestyle="-."
)

plt.xlabel("Normalized Radial Coordinate")
plt.ylabel("Volume-Weighted Fusion Power Density (MW/m³)")
plt.title("Radial Contribution to Fusion Power")
plt.legend()
plt.grid()
plt.show()