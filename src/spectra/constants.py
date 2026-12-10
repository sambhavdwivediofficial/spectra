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

# Radiative / surface constants
EARTH_MEAN_ALBEDO: float = 0.30
# Empirically fit against scripts/validate_accuracy.py's 5-city climate-normal
# set via scripts/calibrate_emissivity.py (mean required value across those
# cities was ~0.463, rounded here). NOT a measured physical constant.
# Known limitation: the per-city required values ranged 0.40-0.52 — this
# single global value minimises overall error but cannot fit every city,
# because humidity/greenhouse strength and land-vs-ocean thermal inertia
# vary by location and are not modelled here (see docs/MATH.md, section 10).
EFFECTIVE_EMISSIVITY: float = 0.463

# Latitude-dependent albedo parameterization (ice-albedo feedback), in the
# spirit of Budyko-Sellers energy-balance climate models (Budyko 1969; North 1975).
ICE_FREE_ALBEDO: float = 0.30
ICE_COVERED_ALBEDO: float = 0.60
ALBEDO_TRANSITION_LATITUDE_DEG: float = 60.0
ALBEDO_TRANSITION_WIDTH_DEG: float = 8.0

# Unit conversion
KELVIN_OFFSET_C: float = 273.15
THERMAL_LAG_DAYS: int = 30
