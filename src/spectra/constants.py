from __future__ import annotations

# Solar and radiation constants
SOLAR_CONSTANT_W_M2: float = 1361.0                 # Mean extraterrestrial solar irradiance (W/m^2)
STEFAN_BOLTZMANN_W_M2_K4: float = 5.670374419e-8    # Stefan-Boltzmann constant (W/m^2/K^4)

# Earth orbital / rotational constants
EARTH_AXIAL_TILT_DEG: float = 23.44                 # Mean axial tilt (obliquity of the ecliptic)
EARTH_MEAN_RADIUS_KM: float = 6371.0

# Atmospheric constants (International Standard Atmosphere, troposphere)
STANDARD_LAPSE_RATE_K_PER_KM: float = 6.5
SEA_LEVEL_STANDARD_PRESSURE_HPA: float = 1013.25
SEA_LEVEL_STANDARD_TEMPERATURE_K: float = 288.15
GAS_CONSTANT_DRY_AIR_J_PER_KG_K: float = 287.05
GRAVITATIONAL_ACCELERATION_M_S2: float = 9.80665

# Time conversion
SECONDS_PER_DAY: float = 86400.0

# Radiative / surface constants
EARTH_MEAN_ALBEDO: float = 0.30
# Calibrated specifically for the latitudinal energy-balance model in
# transport.py (see scripts/calibrate_emissivity.py and docs/WHITEPAPER.md,
# section 10). NOT the value that would suit a model without heat transport —
# adding a transport term changes the whole system's energy balance, so this
# is deliberately far from the "global mean" value (~0.62) a transport-free
# model would calibrate to.
EFFECTIVE_EMISSIVITY: float = 0.37

# Latitudinal heat-transport energy-balance model (see transport.py). These
# stand in for real atmospheric/oceanic circulation moving heat from the
# tropics toward the poles — empirically tuned against known climate normals
# (scripts/calibrate_emissivity.py), not measured physical constants.
HEAT_TRANSPORT_KAPPA_W_M2_K: float = 3.0
EBM_HEAT_CAPACITY_J_M2_K: float = 2.0e7
EBM_LATITUDE_BANDS: int = 36
EBM_SPINUP_YEARS: int = 6

# Latitude-dependent albedo parameterization (ice-albedo feedback), in the
# spirit of Budyko-Sellers energy-balance climate models (Budyko 1969; North 1975).
ICE_FREE_ALBEDO: float = 0.30
ICE_COVERED_ALBEDO: float = 0.60
ALBEDO_TRANSITION_LATITUDE_DEG: float = 60.0
ALBEDO_TRANSITION_WIDTH_DEG: float = 8.0

# Unit conversion
KELVIN_OFFSET_C: float = 273.15
