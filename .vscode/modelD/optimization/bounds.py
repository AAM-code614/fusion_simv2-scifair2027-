


REACTOR_BOUNDS = [
    (4.0, 10.0),     # Major radius (m)
    (2.5, 4.0),      # Aspect ratio
    (1.5, 2.0),      # Elongation
    (0.2, 0.5),      # Triangularity
    (4.0, 8.0),      # Magnetic field (T)
    (5.0, 25.0),     # Plasma current (MA)
    (4.0, 20.0),     # Fuel density (10^19 m^-3)
    (5.0, 25.0),     # Ion temperature (keV)
    (5.0, 25.0),     # Electron temperature (keV)
    (0.1, 1.0),      # Density exponent
    (0.5, 2.0),      # Ion temperature exponent
    (0.5, 2.5)       # Electron temperature exponent
]


def get_magnetic_field_bounds(max_field):

    if not 4.0 <= max_field <= 8.0:
        raise ValueError(
            "Maximum magnetic field must be between 4 and 8 T."
        )

    bounds = REACTOR_BOUNDS.copy()

    bounds[4] = (4.0, max_field)

    return bounds