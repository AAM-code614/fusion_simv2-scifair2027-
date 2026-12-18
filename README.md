# Tokamak Fusion Reactor Systems Model

**2026–2027 Science Fair Project | Python | Work in Progress**

This project develops a simplified zero-dimensional (0-D) D–T tokamak systems model with prescribed radial plasma profiles and constrained numerical optimization. It investigates how geometry, magnetic field, plasma current, density, temperature and profile shape affect fusion power, estimated net electrical output and operating constraints.

The model is a research and educational tool, not a validated reactor design code. Numerical feasibility means that a candidate satisfies the implemented constraints; it does not establish physical stability, sustainable operation, tritium self-sufficiency or engineering feasibility.

## Research questions

- How do uniform and radially varying plasma approximations affect predicted fusion power and pressure?
- How accurately can generalized radial profiles reproduce integrated quantities from a published ITER simulation?
- How do different optimization objectives affect preferred reactor configurations and limiting constraints?
- What trade-offs exist between net electric power and volumetric power density?
- How do magnetic field and plasma stability limits influence high-field versus high-beta design strategies? (Proposed investigation.)

## Development chronology

| Stage | Development |
|---|---|
| Initial blanket study | Simplified WCLL blanket energy recovery and tritium-breeding calculations; distinguished neutron energy from alpha heating. |
| [Model A](.vscode/modelA/) | Uniform D–T plasma, geometry, Bosch–Hale reactivity, pressure, stored energy and beta. |
| [Model B](.vscode/modelB/) | Uniform plasma using volume-averaged inputs derived from digitized ITER profiles. |
| [Model C](.vscode/modelC/) | Radial integration of local fusion power and pressure rather than evaluating nonlinear equations at averaged inputs. |
| [Model D](.vscode/modelD/) | Impurities, confinement, radiation, stability screening, neutron wall loading and simplified plant power balance. |
| Profile fitting | Finite-edge generalized parabolic profiles, ordinary and volume-weighted fitting against ITER reference profiles. |
| Integrated evaluator | Arbitrary candidate configurations evaluated through `eval_reactor()` independently of the optimizer. |
| Single-objective optimization | Constrained differential evolution for net electric power, fusion-to-electric efficiency and net electric power density. |

The earlier blanket study is part of the research history, not a completed neutron-transport or tritium-breeding module in the current model.

## Physics model

### Geometry and radial profiles

For major radius $R$, aspect ratio $A$, minor radius $a=R/A$ and elongation $\kappa$:

$$V=2\pi^2Ra^2\kappa$$

The plasma surface area is approximated by $S=2\pi RC$, where $C$ is the perimeter of an ellipse with semiaxes $a$ and $\kappa a$, calculated using Ramanujan's approximation. Triangularity enters stability screening but not these volume and surface-area expressions.

With self-similar elliptical flux surfaces and normalized radial coordinate $\rho$, the volume and line averages are approximated by

$$\langle f\rangle_V=\int_0^1 2\rho f(\rho)\,d\rho,\qquad \langle f\rangle_L=\int_0^1 f(\rho)\,d\rho.$$

The generated profile is

$$f(\rho)=f_{edge}+(1+\alpha)(\langle f\rangle_V-f_{edge})(1-\rho^2)^\alpha.$$

This construction preserves the specified volume average analytically under the assumed weighting. Numerical integration uses 101 radial samples and Simpson's rule. Fuel density, ion temperature and electron temperature have independent exponents.

Fixed edge-to-volume-average ratios, derived from the digitized reference, are 0.6312 for fuel density, 0.3522 for ion temperature and 0.1076 for electron temperature.

### Composition, fusion and pressure

The generated fuel is a 50:50 D–T mixture. Helium, neon and tungsten densities are fixed fractions of total fuel density: 0.020536, 0.003589 and 6.82412e-8, respectively. Their profiles follow the fuel profile. Electron density follows quasi-neutrality using assumed fully stripped charge states.

$$P_{fus}=V\int_0^1 2\rho n_D n_T\langle\sigma v\rangle(T_i)E_{fus}\,d\rho$$

Bosch–Hale reactivity is evaluated through `fusion_neutron_utils`. Each D–T reaction releases 17.6 MeV, partitioned into 14.1 MeV neutron energy and 3.5 MeV alpha energy.

Thermal pressure includes ion and electron contributions, with temperatures converted from keV to joules. Stored energy is $W=3\langle p\rangle V/2$. Toroidal beta is $\beta=2\mu_0\langle p\rangle/B_T^2$; normalized beta uses $\beta_N=100\beta aB_T/I_p$ with current in MA.

### Confinement and plasma power balance

The Greenwald density is $n_G=10^{20}I_p/(\pi a^2)$ in m^-3, using current in MA. The density constraint uses line-averaged electron density.

The IPB98(y,2) relation is expressed as $\tau_E=K P_{loss,MW}^{-0.69}$, with

$$K=0.0562 H I_p^{0.93}B_T^{0.15}n_{e,19}^{0.41}R^{1.97}\kappa^{0.78}(a/R)^{0.58}M^{0.19}.$$

The evaluator fixes $H=1$ and fuel isotope mass parameter $M=2.5$. Combining the relation with $W=\tau_E P_{loss}$ gives $P_{loss,MW}=(W_{MJ}/K)^{1/0.31}$.

Alpha deposition is assumed complete. Required auxiliary heating is signed:

$$P_{aux}=P_{loss}-P_\alpha,\qquad Q=P_{fus}/P_{aux}$$

The gain expression applies for positive auxiliary heating; zero heating is the ideal ignition boundary. Negative required heating is rejected by the optimizer. Ignition margin is $P_\alpha/P_{loss}$, not a dynamic stability margin.

Effective charge and bremsstrahlung are calculated as diagnostics. Bremsstrahlung is not subtracted again from the total loss inferred through the adopted confinement convention. Detailed line radiation and synchrotron losses are not modeled.

### Operational screening and engineering

The model estimates q95 using an approximate geometry correlation, normalized-beta utilization, Greenwald fraction and average neutron wall loading $P_n/S$. The latter is a plasma-surface proxy, not a resolved first-wall neutron transport calculation.

| Fixed engineering assumption | Value |
|---|---:|
| Effective neutron energy multiplier $M_n$ | 1.15 |
| Plasma-loss heat recovery fraction $\eta_s$ | 0.85 |
| Thermal-to-electric efficiency $\eta_{th}$ | 0.36 |
| Heating wall-plug efficiency $\eta_h$ | 0.40 |
| Other plant consumption fraction $f$ | 0.15 |

$$P_{th}=M_nP_n+\eta_sP_{loss}$$
$$P_{gross}=\eta_{th}P_{th}$$
$$P_{recirc}=P_{aux}/\eta_h+fP_{gross}$$
$$P_{net}=P_{gross}-P_{recirc}$$

The two additional performance metrics are fusion-to-electric efficiency $P_{net}/P_{fus}$ and net electric power density $P_{net}/V$. The latter measures plasma compactness, not whole-plant volume or cost. Engineering constants are provisional scenario assumptions.

## Reference-case benchmarking and profile fitting

The reference data in [`iter_profiles.csv`](iter_profiles.csv) were digitized from Eriksson et al. (2024), *Nuclear Fusion* 64, 126033, Figure 9. The reference geometry uses R=6.2 m, a=2 m, elongation=1.7, B=5.3 T and current=15 MA. The published simulation's heating and fusion gain imply approximately 546 MW of fusion power.

Profile fitting uses bounded scalar minimization of normalized mean squared residuals. The volume-weighted alternative weights squared residuals by $2\rho$ before integration; both normalize by the square of the reference volume average.

| Profile exponent | Assumed | Ordinary fit | Volume-weighted fit |
|---|---:|---:|---:|
| Fuel density | 0.5000 | 0.9725 | 0.8605 |
| Ion temperature | 1.0000 | 0.8432 | 0.6909 |
| Electron temperature | 1.0000 | 1.0825 | 0.8310 |

The profile-only comparison below uses the same geometry and equal D–T mixture in every case.

| Profile set | Fusion power (MW) | Difference from digitized case |
|---|---:|---:|
| Digitized reference | 548.43 | — |
| Assumed exponents | 547.11 | -0.24% |
| Ordinary fitted profiles | 591.18 | +7.79% |
| Volume-weighted fitted profiles | 545.67 | -0.50% |

A better pointwise fit does not necessarily improve an integrated nonlinear quantity. The volume-weighted fit is used for the integrated reference-case benchmark; exponents remain independent optimization variables.

| Integrated metric | Earlier digitized Model D | Generated weighted profiles |
|---|---:|---:|
| Plasma volume (m³) | 832.21 | 832.21 |
| Fusion power (MW) | 548.28 | 545.64 |
| Pressure (kPa) | 297.11 | 298.51 |
| Stored energy (MJ) | 370.89 | 372.64 |
| Beta (%) | 2.658 | 2.671 |
| Normalized beta | 1.879 | 1.887 |
| Line electron density (10^19 m^-3) | 10.407 | 10.329 |
| Greenwald fraction | 0.8719 | 0.8653 |
| Plasma loss (MW) | 143.48 | 147.14 |
| Confinement time (s) | 2.585 | 2.533 |
| Bremsstrahlung (MW) | 17.73 | 18.04 |

These are reported development runs, not automated regression results. The reference is not an independent validation of predictive accuracy; it is also used to derive profile and composition assumptions. The generated reference candidate has q95 approximately 2.967 and narrowly fails the optimization minimum of 3.0. No constraint adjustment was made to force it to pass.

## Optimization

### Architecture

`ReactorParameters` stores the 12 independent variables. `eval_reactor()` generates radial profiles, constructs physics inputs, evaluates the plasma and plant models and returns `ReactorResults`. The optimizer separately evaluates objective functions and constraint residuals.

### Search bounds

| Variable | Minimum | Maximum |
|---|---:|---:|
| Major radius (m) | 4 | 10 |
| Aspect ratio | 2.5 | 4 |
| Elongation | 1.5 | 2 |
| Triangularity | 0.2 | 0.5 |
| Magnetic field (T) | 4 | 8 |
| Plasma current (MA) | 5 | 25 |
| Average fuel density (10^19 m^-3) | 4 | 20 |
| Average ion temperature (keV) | 5 | 25 |
| Average electron temperature (keV) | 5 | 25 |
| Density exponent | 0.1 | 1 |
| Ion temperature exponent | 0.5 | 2 |
| Electron temperature exponent | 0.5 | 2.5 |

The density variable is converted to m^-3 before constructing `ReactorParameters`. These are exploratory bounds, not an independently validated reactor design envelope.

### Constraints

All eight residuals must be nonnegative.

| Constraint | Requirement |
|---|---|
| Greenwald fraction | <= 1.0 |
| Normalized beta | <= 3.0 |
| q95 | >= 3.0 |
| Average neutron wall loading | <= 2 MW/m² |
| Central ion temperature | <= 40 keV |
| Central electron temperature | <= 40 keV |
| Auxiliary heating | >= 0 MW |
| Net electric power | >= 0 MW |

The first six residuals are dimensionless; the last two are expressed in MW. These are screening criteria, not a complete physical feasibility test.

### Algorithm and objectives

SciPy `differential_evolution` uses a nonlinear constraint, `maxiter=500`, `popsize=10`, `tol=0.01`, `polish=False` and a specified random seed. The objective functions return negative values because SciPy minimizes.

| Objective function | Quantity maximized |
|---|---|
| `maximize_net_electric_power` | Net electric power (MW) |
| `maximize_fusion_to_electric_efficiency` | Net electric / fusion power |
| `maximize_net_electric_power_density` | Net electric power / plasma volume (kW/m³) |

### Reported single-objective results

| Metric | Maximum power | Maximum efficiency | Maximum power density |
|---|---:|---:|---:|
| Net electric power (MW) | 1889.88 | 442.93 | 188.75 |
| Fusion power (MW) | 5690.61 | 1327.64 | 566.93 |
| Efficiency (%) | 33.2105 | 33.3619 | 33.2937 |
| Net power density (kW/m³) | 340.60 | 189.40 | 1299.09 |
| Plasma volume (m³) | 5548.75 | 2338.56 | 145.30 |
| Major radius (m) | 9.977 | 8.555 | 4.010 |
| Aspect ratio | 2.658 | 2.958 | 3.923 |
| Elongation | 2.000 | 1.656 | 1.756 |
| Magnetic field (T) | 7.049 | 5.697 | 7.825 |
| Plasma current (MA) | 24.934 | 17.831 | 8.209 |
| Average fuel density (10^19 m^-3) | 5.097 | 4.645 | 15.649 |
| Average ion temperature (keV) | 24.943 | 15.727 | 10.611 |
| Average electron temperature (keV) | 15.363 | 10.779 | 5.256 |
| Beta (%) | 1.762 | 1.716 | 1.893 |
| Normalized beta | 1.870 | 1.585 | 1.844 |
| Greenwald fraction | 0.9959 | 0.8095 | 0.7475 |
| q95 | 7.205 | 3.798 | 3.138 |
| Wall loading (MW/m²) | 2.0000 | 0.8077 | 1.9984 |
| Auxiliary heating (MW) | 3.911 | 0.0152 | 0.1791 |
| Fusion gain | 1455 | 87244 | 3165 |

All three candidates satisfy the implemented constraints. These are best observed candidates, not proven global optima. The efficiency run converged after 136 generations; its seed was not confirmed in the reported output.

### Repeat-run comparison

| Seed | Max-power result (MW) | Converged | Max-density result (kW/m³) | Converged |
|---|---:|---|---:|---|
| 42 | 1889.34 | Yes | 1282.92 | No |
| 43 | 1889.88 | No | 1299.09 | No |
| 44 | 1871.96 | No | 1295.45 | Not reported |

All six runs returned feasible candidates. The relative ranges (range divided by mean) are approximately 0.95% and 1.25%, respectively. Similar objective values do not establish unique designs or global convergence. The power-density candidates have substantially different fuel densities and ion temperatures.

## Interpretation of results

### Efficiency ceiling

Substituting the plasma power balance and fixed engineering assumptions into the efficiency equation gives

$$\frac{P_{net}}{P_{fus}}=0.333644318-2.2399\frac{P_{aux}}{P_{fus}}=0.333644318-\frac{2.2399}{Q}.$$

For nonnegative auxiliary heating, the analytical upper bound is 33.3644%. The numerical efficiency result is within approximately 0.00257 percentage points of this ceiling. Efficiency maximization is therefore equivalent to minimizing auxiliary heating relative to fusion power in this model, and does not uniquely favor a reactor size. The ceiling is not universal to fusion plants.

### Geometry and power density

The neutron wall-loading constraint and efficiency ceiling imply

$$\frac{P_{net}}{V}\leq 0.333644318\frac{17.6}{14.1}L_{n,max}\frac{S}{V}.$$

For the assumed geometry, $S/V=C/(\pi a^2\kappa)$, which scales as $1/a$ at fixed elongation. This helps explain the small major radius and high aspect ratio of the power-density candidates. All three operate near the neutron wall-loading and ignition boundaries. The maximum-power candidates instead favor large dimensions and approach both the density and wall-loading limits.

### High-field versus high-beta strategies

At fixed temperature, composition and profile shapes, fusion power density scales approximately as $\beta^2B_T^4$. The current power-density solutions favor fields near the upper bound but do not approach the normalized-beta limit. The present model does not penalize magnet cost or stress explicitly, and its aspect-ratio bounds exclude spherical tokamaks. Thus the current results do not establish that high-field designs are generally superior to high-beta designs.

## Repository organization

Key source paths (not an exhaustive file listing):

```text
.vscode/
  modelA/                       Uniform baseline
  modelB/                       Volume-averaged baseline
  modelC/                       Radial integration
  modelD/
    data/
      datamodels.py
      plasmaprofiles.py
    physics/
      confinement.py
      engineering.py
      fusionpower.py
      neutronics.py
      plasmageometry.py
      radiation.py
      stability.py
    simulation/
      simreactor.py
    optimization/
      bounds.py
      constraints.py
      objectives.py
      optimizer.py
    tests/
      itervalidation.py
      profilevalidation.py
iter_profiles.csv
README.md
```

## Running the model

The code uses Python, NumPy, SciPy, pandas, Matplotlib and `fusion_neutron_utils`. Use an environment with these packages installed. Exact dependency versions should be recorded for reproducibility.

From the repository root:

```bash
python .vscode/modelD/tests/itervalidation.py
python .vscode/modelD/tests/profilevalidation.py
```

The profile script reads the CSV relative to the working directory and displays plots. The ITER script prints reference outputs and constraint residuals.

For optimization, the following example can be used in a local driver in `.vscode/modelD/`:

```python
import numpy as np
from optimization.optimizer import optimize_reactor, create_reactor_parameters
from optimization.objectives import maximize_net_electric_power_density
from optimization.constraints import calc_constraint_residuals
from simulation.simreactor import eval_reactor

result = optimize_reactor(seed=43, objective=maximize_net_electric_power_density)
parameters = create_reactor_parameters(result.x)
outputs = eval_reactor(parameters)
residuals = calc_constraint_residuals(outputs)

print(result.success, result.message)
print(parameters)
print(outputs)
print(residuals)
print('Feasible:', np.all(residuals >= 0))
```

The other two objective functions can be substituted without changing the optimizer. `result.success` reports optimizer termination status, not constraint feasibility. The checked-in optimizer currently also prints an ITER candidate diagnostic when imported.

## Limitations and future work

- Empirical confinement and approximate stability correlations are extrapolated beyond a single benchmark. No full equilibrium, MHD, transport or disruption analysis is performed.
- The normalized toroidal-flux coordinate is approximated as a geometric radial coordinate; finite-edge profiles do not resolve the pedestal. Numerical integration sensitivity should be checked, especially for small exponents.
- Fixed impurity ratios and charge states do not model ash accumulation, erosion or impurity transport. Fully stripped tungsten is a simplification.
- Independent ion and electron temperatures are prescribed without separate species energy balances or collisional exchange. Large temperature differences may not be sustainable.
- Near-ignition gain is extremely sensitive to small errors in power balance. Current-drive demand, magnet power and other plant loads are not explicitly resolved. The fixed plant fraction is not a substitute for these engineering calculations.
- Neutron wall loading is an average proxy; blanket thickness, shielding, divertor loading, tritium breeding and magnet stress are not modeled.
- Optimization bounds and engineering constants influence the solutions. Repeat runs do not prove global optimality.

### Planned experiments (not yet implemented)

1. Approximate Pareto frontier using an epsilon-constraint approach: maximize net electric power density subject to progressively increasing minimum net electric power, retaining the original eight constraints.
2. Magnetic field sensitivity: vary the upper field bound from 4 to 8 T and examine beta, geometry, performance and limiting constraints.
3. Normalized-beta limit sensitivity: investigate hypothetical limits from 2 to 4 and their interaction with field limits; these scenarios are not claims of attainable stability.
4. Investigate conventional versus spherical tokamak regimes only after checking geometry, confinement and stability correlations for low aspect ratios.
5. Assess numerical resolution, parameter uncertainty, robustness and comparison with a random-search baseline.

## References and reproducibility

- Eriksson et al. (2024), *Nuclear Fusion* **64**, 126033, Figure 9 — ITER integrated-modeling reference profiles.
- [Published ITER/DEMO parameter comparison (2022)](https://link.springer.com/article/10.1007/s43673-022-00040-9) — reference reactor parameters.
- Bosch–Hale D–T reactivity parametrization, implemented through `fusion_neutron_utils`.
- IPB98(y,2) empirical H-mode energy confinement scaling.
- Greenwald density scaling, Troyon normalized-beta screening and approximate Sauter q95 correlation.

Complete bibliographic details and the applicability of the empirical correlations should be verified against original publications before the final report. Record code commit, dependency versions, input assumptions, seeds, convergence status, objective values and constraint residuals for each experiment.

---

*Status: December 17, 2026 (Houston local date). Code snapshot: [adbb99d — Optimization implemented](https://github.com/AAM-code614/fusion_simv2-scifair2027-/commit/adbb99dd56a47cf3e61b6699af2054c7f5724f40). Numerical tables summarize reported development runs and have not been independently rerun for this README.*
