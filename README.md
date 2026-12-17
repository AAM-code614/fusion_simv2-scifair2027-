# Tokamak Fusion Reactor Systems Model

**2026–2027 Science Fair Project | Python | Work in Progress**

This repository documents the development of a simplified **zero-dimensional (0-D) tokamak fusion reactor systems code**. Its purpose is to explore how plasma conditions, reactor geometry, magnetic parameters, and eventually radial profile shapes influence fusion output, operating constraints, and estimated net electrical power.

The project began with a simplified reactor energy and tritium-breeding calculation, then progressed toward a physics-based reactor model benchmarked against published ITER simulations. The longer-term goal is **constrained numerical optimization of hypothetical tokamak configurations**, not prediction of the performance of a buildable fusion power plant.

> **Scope and caution:** This is a science-fair research model, not a validated engineering design tool. It uses empirical confinement scaling, approximate geometry, digitized reference profiles, and simplified balance-of-plant assumptions. A configuration passing the implemented screening criteria is not thereby proven stable, self-sustaining, or constructible.

## Research questions

1. How do geometric, magnetic, and plasma operating parameters affect fusion power and estimated net electrical output in a simplified D–T tokamak model?
2. How much does accounting for radial density and temperature variation change predictions compared with uniform-plasma approximations?
3. How do impurities and engineering power consumption alter the predicted operating point?
4. Which hypothetical configurations perform best *within the model's stated assumptions and constraints*?
5. In a later phase, how does allowing density and temperature profile shapes to vary change the optimization results?

## Development chronology

The stages below reflect the progression of the research and the retained `modelA`–`modelD` implementations. The model labels are **development versions**, not four independently validated reactor designs. Repository commits from November 28–29, 2026 document several of the later steps; the full research chronology began before those commits.

### Stage 0 — Initial blanket and plant-energy calculations

The original study explored approximate energy recovery and tritium breeding in a conceptual water-cooled lithium-lead (WCLL) blanket. Early calculations separated fusion neutron power, blanket energy multiplication, thermal-to-electric conversion, recirculating power, and tritium-breeding probabilities. Literature values informed preliminary assumptions.

This stage exposed an important modeling issue: **alpha-particle energy remains in the plasma, while neutron energy is predominantly deposited in the surrounding reactor structures**. Treating these energy flows separately is essential to avoid double counting when estimating thermal recovery and electrical output.

The early blanket and breeding models are part of the project's research history; they are **not represented as a completed, predictive tritium-breeding simulation in the current repository**.

### Stage 1 — Model A: Uniform-plasma baseline

The first retained model introduced the basic geometry and plasma calculations:

- Elongated toroidal plasma volume, approximated as `V = 2 pi^2 R a^2 kappa`.
- D–T fusion power using fuel densities, temperature-dependent Bosch–Hale reactivity, and 17.6 MeV released per reaction.
- Thermal plasma pressure, stored energy, magnetic beta, and normalized beta.
- ITER-like dimensions and magnetic parameters for initial comparisons.

The uniform model was intentionally simple. Using nominal or centrally peaked literature density and temperature values uniformly over the full plasma led to substantially different predictions than a model using radial distributions. This motivated investigating what published values actually represent: **central**, **line-averaged**, or **volume-averaged** quantities.

**Retained code:** [`modelA`](.vscode/modelA/).

### Stage 2 — Model B: Volume-averaged reference inputs

The project next used digitized density and temperature profiles from a published ITER simulation, and calculated volume averages for use in the original uniform-plasma equations. This distinguished D and T densities and allowed ion and electron temperatures to differ.

A key mathematical development was the approximation for self-similar elliptical flux surfaces:

`<f>_V = integral_0^1 [2 rho f(rho)] d rho`

This differs from a simple arithmetic average over equally spaced radial samples. The radial weighting represents the greater plasma volume occupied by outer shells.

Using volume-averaged inputs provided a more defensible baseline than assigning central temperatures and densities to the entire plasma. However, averaging the inputs **before** evaluating nonlinear fusion reactivity cannot generally reproduce the result of calculating fusion power locally and then integrating.

**Retained code:** [`modelB`](.vscode/modelB/).

### Stage 3 — Model C: Radial integration of fusion power and pressure

Model C evaluated fusion power density and thermal pressure across a discretized radial profile and then integrated the local results over the plasma:

`P_fusion = V integral_0^1 [2 rho n_D(rho) n_T(rho) <sigma v>(T_i(rho)) E_f] d rho`

Pressure was similarly calculated locally and volume averaged before deriving stored energy and beta. The initial comparison used **101 points in normalized radial coordinate** and a digitized profile dataset from an ITER simulation.

The resulting reference-case values reported during development were approximately:

| Quantity | Model C (reported reference case) |
|---|---:|
| Plasma volume | 832.21 m³ |
| Fusion power | 548.28 MW |
| Volume-averaged thermal pressure | 282.77 kPa |
| Stored thermal energy | 353 MJ |
| Beta | 2.530% |
| Normalized beta | 1.788 |

The reported fusion power was close to an **approximately 546 MW value inferred from the published simulation's heating power and fusion gain**, but that comparison is not an independent full validation: source cases, volume conventions, digitization, and included pressure components may differ.

**Retained code:** [`modelC`](.vscode/modelC/).

### Stage 4 — Model D: Impurities, confinement, stability, radiation, and plant power

Model D extended the profile-based plasma calculation to include D, T, helium, neon, and tungsten ion densities. Electron density is estimated from quasi-neutrality, and thermal plasma pressure includes separate ion and electron contributions. The implementation currently assumes fixed ion charge states for the included impurity species; these are simplifications, particularly for tungsten.

The later modules added:

- **Confinement and density limits:** line-averaged electron density, Greenwald fraction, empirical IPB98(y,2)-based energy-confinement time, and an inferred steady-state power-loss estimate.
- **Radiation:** effective charge (`Z_eff`) and approximate bremsstrahlung power. Impurity line radiation and synchrotron radiation are not modeled in detail.
- **Fusion heating and gain:** neutron/alpha energy partition, deposited alpha heating, required external heating, fusion gain `Q`, and an alpha-heating-to-loss ratio labeled ignition margin.
- **Operational screening:** approximate `q95` from a published geometry correlation, normalized-beta utilization against a provisional Troyon-style limit, and Greenwald fraction.
- **Neutronics proxy:** approximate plasma surface area and average neutron wall loading. This is **not** a neutron-transport or tritium-breeding calculation.
- **Plant engineering:** recoverable thermal power, gross electrical output, auxiliary-heating electrical demand, other recirculating loads, net electrical power, and fusion-to-net-electric efficiency.

Illustrative reported plasma values from this development stage:

| Quantity | Model D (reported reference case) |
|---|---:|
| Fusion power | 548.28 MW |
| Volume-averaged thermal pressure | 297.11 kPa |
| Stored thermal energy | 371 MJ |
| Beta | 2.658% |
| Normalized beta | 1.879 |
| Line-averaged electron density | 1.040746 × 10²⁰ m⁻³ |
| Greenwald fraction | 0.87189 |
| Energy-confinement time | approximately 2.585 s |
| Bremsstrahlung power | approximately 17.73 MW |

These figures document checkpoints reported during development, not an automatically generated regression report for the current commit.

The engineering model uses explicit **fixed, provisional assumptions** rather than optimizing the efficiencies themselves. The current defaults are:

| Engineering parameter | Default |
|---|---:|
| Effective neutron energy multiplier | 1.15 |
| Surface heat recovery fraction | 0.85 |
| Thermal-to-electric efficiency | 0.36 |
| Auxiliary heating wall-plug efficiency | 0.40 |
| Other plant consumption / gross electric power | 0.15 |

The numbers above are simplifying scenario assumptions; they should not be presented as validated estimates for a specific reactor design.

**Retained code:** [`modelD`](.vscode/modelD/).

### Stage 5 — Generalized parabolic radial-profile generator

After building the ITER-profile benchmark, the project began moving toward **arbitrary candidate reactor configurations**. The latest `modelD/data/plasmaprofiles.py` contains `generate_parabolic_profiles(...)`, which makes the radial shape adjustable without requiring a new digitized simulation for every optimization candidate.

The implemented finite-edge generalized parabolic profile is:

`f(rho) = f_edge + (1 + alpha) (<f>_V - f_edge) (1 - rho^2)^alpha`

Here `<f>_V` is the prescribed volume average, `f_edge` is the edge value, and `alpha` controls peaking. Within the assumed shell-volume weighting, the construction preserves the specified volume average analytically. It can be applied separately to fuel density, ion temperature, and electron temperature.

**Important limitation:** The analytical profile generator is implemented, but a fully integrated optimization driver and automated generation of complete candidate reactor profiles are **not yet established in this repository**. Different profile shapes are mathematical inputs; the code does not calculate whether a given shape can be maintained by plasma heating, fueling, and transport.

## Model architecture

Current source files are organized by retained model version under `.vscode/`:

```text
.
├── .vscode/
│   ├── modelA/                 # Initial uniform plasma
│   ├── modelB/                 # Volume-averaged inputs
│   ├── modelC/                 # Radial fusion-power/pressure integration
│   └── modelD/                 # Current expanded systems model
│       ├── data/
│       │   ├── datamodels.py
│       │   └── plasmaprofiles.py
│       ├── physics/
│       │   ├── confinement.py
│       │   ├── engineering.py
│       │   ├── fusionpower.py
│       │   ├── neutronics.py
│       │   ├── plasmageometry.py
│       │   ├── radiation.py
│       │   └── stability.py
│       └── tests/
│           └── itervalidation.py
├── iter_profiles.csv          # Digitized ITER simulation profiles
└── main.py                    # Currently empty
```

The Model D modules are intended to connect in this order:

1. **Input parameters:** geometry, magnetic field/current, D–T and impurity radial densities, temperatures, confinement and engineering assumptions.
2. **Plasma calculations:** geometry, local fusion power, radial thermal pressure, volume averages, stored energy, alpha/neutron power.
3. **Operating estimates:** line electron density, confinement time, power loss, radiation, auxiliary heating, stability-screening quantities, and wall loading.
4. **Plant estimates:** thermal recovery, gross electricity, recirculation, net electricity, and efficiency.
5. **Future optimizer:** trial parameter vector → generate radial profiles → evaluate model → check constraints → compare feasible objectives.

## Illustrative validation methodology

A published ITER-like reference scenario provides a consistent starting point for testing equations, units, and sensitivity to radial profiles. The retained code references ITER-like geometry (`R = 6.2 m`, `a = 2.0 m`, `kappa = 1.7`), plasma current (`15 MA`), and magnetic field (`5.3 T`). The CSV records digitized plasma profiles from a 2024 ITER integrated-modeling study.

The comparisons from Models A through D isolate successive modeling choices: uniform inputs, volume-averaged inputs, radial integration, and impurities. They are a useful **model-development comparison**, not proof that every code output reproduces a single published operating scenario.

There are additional limitations in the approximations used: normalized toroidal-flux radius is treated as a geometric radial coordinate for integration, plasma cross-sectional geometry is simplified, and thermal pressure excludes a self-consistent treatment of energetic-particle pressure. An approximate `q95` formula and a beta limit are screening tools rather than a comprehensive MHD stability analysis.

## Running the code

The project is written in Python and currently depends on packages including `numpy`, `scipy`, `pandas`, `matplotlib`, and `fusion_neutron_utils` (for Bosch–Hale D–T reactivity). No repository-level dependency lockfile or automated installation instructions are currently committed.

The principal reference-case script is:

```bash
python .vscode/modelD/tests/itervalidation.py
```

**Current execution caveat:** The checked-in Model D test script refers to `plasmaprofiles.profiles`, but the current `plasmaprofiles.py` does not load a `profiles` DataFrame. The CSV is available at repository root. The test script therefore needs a small data-loading update before it can be treated as a reproducible out-of-the-box run. `main.py` is also empty. The dataclass annotations describe radial quantities as floats although many calculations use arrays; these annotations should be clarified during refactoring.

## Next phase: Optimization

The planned study will vary a bounded set of plasma and geometry parameters and compare feasible reactors according to model-predicted output. A practical progression is:

1. Make Model D evaluation independent of hardcoded ITER CSV profiles; use the CSV only for benchmarking.
2. Convert average density, average ion/electron temperatures, and profile-shape exponents into fully generated radial species profiles, with explicitly documented impurity-ratio assumptions.
3. Implement a single `evaluate_reactor(configuration)` function that computes and returns all performance metrics and operating margins.
4. Validate numerical behavior, unit conventions, and reference-case results. Flag nonphysical conditions, especially negative auxiliary-heating demand, before computing net electrical power.
5. Specify literature-justified parameter bounds and constraints for Greenwald fraction, normalized beta, approximate `q95`, wall loading, aspect ratio, and other applicable limits.
6. Establish a random-search baseline; then compare with a global optimizer such as SciPy differential evolution, including repeat runs and convergence tests.
7. Compare possible objectives: maximum net electrical power, maximum fusion-to-net-electric efficiency, and electric output relative to a clearly defined reactor-size proxy.
8. Consider multi-objective/Pareto analysis only after single-objective runs are repeatable and validated.

**Scientific interpretation:** Optimization may find the best mathematical candidate *within this simplified model*. It does not show that the resulting density/temperature profiles are dynamically attainable, that the magnet/blanket can be engineered, or that tritium self-sufficiency is achieved.

## Key references and physical basis

- **Eriksson et al. (2024)**, *Nuclear Fusion* **64**, 126033. Used for an ITER integrated-modeling reference case and digitized profiles. [Article DOI](https://doi.org/10.1088/1741-4326/ad7b4f) *(verify DOI against the final source citation before publication)*.
- **ITER / DEMO published parameter tables** — reference dimensions, fields, currents, and operating comparisons; consult the original paper or documentation rather than interpreting every tabulated value as a consistent flat-top simulation input. [2022 reactor concepts article](https://link.springer.com/article/10.1007/s43673-022-00040-9).
- **Bosch–Hale D–T reactivity parametrization** — used through `fusion_neutron_utils` to calculate temperature-dependent fusion reaction rates.
- **IPB98(y,2) energy-confinement scaling** — empirical H-mode confinement relation used in the simplified power-loss calculation. Conventions for radiation-adjusted confinement must be stated in any quantitative report.
- **Greenwald density scaling** — empirical density-limit screening condition.
- **Approximate geometric `q95` correlation attributed to Sauter et al.** — implemented in `stability.py`; its range and geometry conventions should be checked against the complete published formula before relying on it as a strict feasibility criterion.

## Reproducibility and future documentation

For the final science-fair report, record the version/commit, source and processing method for the digitized ITER CSV, the exact assumptions of each model, fixed engineering constants, all optimization bounds, the full constraint list, the algorithm and random seed, runtime, repeat-run variability, and plots of feasibility and objective convergence.

The original source files remain under `.vscode/modelA`–`.vscode/modelD` to preserve the chronology. A later cleanup may move source code out of `.vscode`, add an explicit environment file, and remove committed `__pycache__` files, without changing the historical model versions.

---

*Project status documented through the November 29, 2026 repository commits. This README describes implemented components and the planned optimization separately.*
