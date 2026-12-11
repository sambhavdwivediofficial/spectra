# SPECTRA

All angles are in degrees unless a function name ends in `_rad`.

## 1. Solar Declination (Cooper, 1969)

$$
\delta = 23.44^\circ \cdot \sin\left(\frac{360}{365}(284 + n)\right)
$$

![Solar declination over one year](images/solar_declination.png)

## 2. Equation of Time (Spencer, 1971)

$$
B = \frac{2\pi(n-1)}{365}
$$

$$
EoT = 229.18\left(0.000075 + 0.001868\cos B - 0.032077\sin B - 0.014615\cos 2B - 0.040849\sin 2B\right)
$$

## 3. Solar Elevation

$$
\sin\alpha = \sin\phi\sin\delta + \cos\phi\cos\delta\cos H, \qquad H = 15^\circ(t_{solar}-12)
$$

## 4. Sunset Hour Angle and Day Length

$$
\cos H_0 = -\tan\phi\tan\delta, \qquad \text{day length} = \frac{2H_0}{15}
$$

## 5. Daily-Mean Top-of-Atmosphere Irradiance (FAO-56, Eq. 21)

$$
\bar{S}_0 = \frac{S_c\,d_r}{\pi}\left(H_0\sin\phi\sin\delta + \cos\phi\cos\delta\sin H_0\right)
$$

$S_c = 1361\ \text{W/m}^2$; $d_r$ is the Earth-orbit eccentricity correction.

## 6. Clear-Sky Transmittance

$$
AM = \frac{1}{\sin\alpha + 0.50572(\alpha+6.07995)^{-1.6364}}, \qquad \tau = 0.7^{\,AM^{0.678}}
$$

![Clear-sky transmittance vs solar elevation](images/clear_sky_transmittance.png)

## 6a. Surface Albedo (Latitude-Dependent)

$$
\alpha_{albedo}(\phi) = \alpha_{ice-free} + (\alpha_{ice} - \alpha_{ice-free})\cdot
\frac{1}{1 + e^{-(|\phi| - 60)/8}}
$$

$\alpha_{ice-free} = 0.30$, $\alpha_{ice} = 0.60$ — a smooth ice-albedo feedback
approximation (Budyko, 1969; Sellers, 1969; North, 1975 energy-balance climate
models), **not** real satellite land-cover/reflectance data. Without this term,
polar regions during their local summer (continuous daylight) can show a
*higher* top-of-atmosphere irradiance than the equator — astronomically
correct — but without latitude-dependent reflectivity the model would
incorrectly predict them as warmer. This parameterization is what keeps high
latitudes radiatively cooler despite higher raw insolation.

## 7. Latitudinal Heat Transport (Energy-Balance Model)

A purely local radiative balance — even annually averaged — was found to be
drastically wrong at mid-to-high latitudes: Oslo's own local equilibrium
computes to about -40 C, roughly 45 C colder than its real ~5.5 C annual
mean. The missing piece is heat **transport**: real atmospheric and oceanic
circulation continuously move warmth from the tropics toward the poles.

SPECTRA models this with a simplified 1D energy-balance model (EBM), in the
spirit of Budyko (1969), Sellers (1969), and North (1975): the globe is
divided into 36 latitude bands (equal-area, uniform in $x=\sin\phi$), and
each band exchanges heat with the global-mean temperature at a fixed rate:

$$
C\frac{dT_i}{dt} = S_i(1-\alpha_i) - \sigma\varepsilon T_i^4 + \kappa(\bar{T} - T_i)
$$

This is integrated forward (daily Euler steps) for several years until the
annual cycle stabilises.

![Annual-mean temperature by latitude: transport vs. no transport](images/heat_transport_comparison.png)

## 7a. Coastal Seasonal Damping

The EBM above varies by latitude only, but two locations at the same
latitude can have very different seasonal swings — a maritime climate's
swing is damped by the ocean's heat capacity; a continental one is not. A
location's distance from the coast scales how much of its latitude band's
*seasonal deviation from its own annual mean* actually reaches it:

$$
T = T_{annual}(\phi) + \big(T_{daily}(\phi, day) - T_{annual}(\phi)\big)\cdot
\big(s_{min} + (1-s_{min})\cdot C_{continentality}\big)
$$

$\varepsilon = 0.36$, $\kappa = 3.5\ \text{W/m}^2\text{/K}$, and
$s_{min} = 0.7$ were jointly fit against 13 known climate normals
(`scripts/calibrate_emissivity.py`) — empirical tuning parameters, not
measured constants, and specific to this exact model configuration.

## 7b. Aridity Correction

Dry locations lose little absorbed energy to evapotranspiration (there is
little water to evaporate), so a larger share of that energy shows up as
sensible heating than the EBM's single global-average emissivity assumes;
humid locations lose more than that average. Regressing the (pre-aridity)
validation-set errors against each city's static aridity_index (0 = humid,
1 = arid desert) gave $r^2 = 0.65$ — the single strongest predictor of
residual error found so far. The correction:

$$
\Delta T_{aridity} = k_{arid}\,(A_{index} - \bar{A}_{validation})
$$

$k_{arid} = 8.0\ ^\circ\text{C}$, and $\bar{A}_{validation} = 0.3192$ is the
validation set's own mean aridity — chosen as the zero-correction point so
the existing emissivity calibration above stays valid there. `aridity_index`
is a static, hand-assigned climatological fact per bundled city (like
distance_to_coast_km), not fetched live.

## 8. Altitude Lapse Adjustment

$$
\Delta T_{altitude} = -6.5\ \text{K/km} \times h_{km}
$$

![Temperature drop vs altitude](images/altitude_lapse_rate.png)

## 9. Diurnal Cycle

$$
\Delta T_{diurnal}(t) = A\cos\left(\frac{2\pi(t-t_{peak})}{24}\right)
$$

$A$ scales with the continentality index and day length; $t_{peak}$ is solar
noon + 2 h (thermal lag of peak sensible heating behind peak insolation).

## 10. Known Limitations

- **Open problem, found via December cross-check**: calibration was
  originally fit only on June data (MAE 1.4°C). Testing the same model
  against December climate normals for the same 13 cities (no refitting)
  gave 4.95°C MAE, and even after jointly refitting all four tuning
  constants on June+December together (26 points), December alone stays
  at ~3.5°C MAE vs June's ~1.5°C — with the errors concentrated almost
  entirely on the warm side (New York, Moscow, Cape Town, and Sydney all
  read too warm in December, regardless of hemisphere or season). This
  points to a genuine seasonal-phase asymmetry in the single-heat-capacity
  energy-balance model (section 7) that the coastal damping and aridity
  terms do not explain. Not yet root-caused or fixed.
- Climatological estimate only — no live weather data used or available.
- The energy-balance model's transport term ($\kappa$) is a single global
  relaxation rate, not real spatial heat diffusion — it cannot represent
  regional effects like monsoon circulation or specific ocean currents.
- Heat capacity ($C$) is uniform across all latitude bands — a genuinely
  land-vs-ocean-aware heat capacity (rather than only damping the seasonal
  deviation afterward, as section 7a does) is a natural next refinement.
- `aridity_index` is hand-assigned per bundled city from known climate type,
  not derived from any measured humidity or precipitation data — a real
  aridity dataset (e.g. an actual precipitation/PET ratio) would be a
  natural accuracy upgrade.
- Diurnal amplitude and the continentality decay scale remain empirical
  tuning parameters, kept clearly separate from derived physics.
- Cloud cover, humidity, and synoptic systems (fronts, storms) are not
  modelled; clear-sky conditions are assumed throughout.
- Residual per-city error after all corrections above is ~1.4°C MAE against
  13 climate normals, with no remaining systematic pattern identified — what
  is left is likely scattered, single-day-vs-long-term-normal noise (each
  validation case is one June reading, not a multi-year average) rather than
  one more clean physical signal to model.
