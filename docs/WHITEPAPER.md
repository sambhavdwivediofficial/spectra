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

## 7. Radiative Equilibrium Temperature

$$
T_{eq} = \left(\frac{\bar{S}_0\,\tau\,(1-\alpha_{albedo})}{\sigma\,\varepsilon_{eff}}\right)^{1/4}
$$

No additional $/4$ geometric factor is applied — $\bar{S}_0$ is already a
24-hour, latitude-specific average, unlike the raw solar constant used in
whole-planet energy-balance models.

$\varepsilon_{eff} = 0.62$ is an empirically tuned effective emissivity
(reproduces the observed ~288 K mean surface temperature), **not** a measured
physical constant.

## 7a. Annual-Mean Baseline and Planck Feedback (Seasonal Damping)

$$
T_{annual} = \left(\frac{\bar{F}_{annual}}{\sigma\,\varepsilon_{eff}}\right)^{1/4}, \qquad
\lambda = 4\sigma\varepsilon_{eff} T_{annual}^3, \qquad
\Delta T_{seasonal} = \frac{F_{lagged} - \bar{F}_{annual}}{\lambda}
$$

$\bar{F}_{annual}$ is absorbed irradiance averaged over all 365 days of the
year; $\lambda$ is the Planck radiative-feedback parameter. A full
quartic recompute from a single (even lagged) day's absorbed irradiance has
no heat-transport term, so low-insolation extremes (deep high-latitude
winter) collapse toward implausible cold. This linearization — standard in
simple climate models — treats the annual mean as the stable baseline that
real heat storage/transport maintains, and only perturbs it by the
*linear* temperature response to today's anomaly, bounding the swing.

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

- Climatological estimate only — no live weather data used or available.
- `EFFECTIVE_EMISSIVITY` was empirically fit against 5 known climate normals
  (see `scripts/calibrate_emissivity.py`). The per-city required value ranged
  0.40–0.52; a single global constant minimises total error (~21°C MAE before
  fitting, ~7°C after) but cannot close the gap for every location.
- The residual error is systematic by climate type, not random: humid,
  ocean-dominated locations (e.g. Singapore) need a stronger greenhouse/
  thermal-inertia effect than this model provides; this is the model's
  next open problem, not yet solved.
- Diurnal amplitude and the continentality decay scale remain empirical
  tuning parameters, kept clearly separate from derived physics.
- Cloud cover, humidity, and synoptic systems (fronts, storms) are not
  modelled; clear-sky conditions are assumed throughout.
- Heat/energy **transport** (atmospheric + oceanic circulation moving warmth
  from tropics to poles) is not modelled directly — the annual-mean +
  Planck-feedback approach above is a simplified stand-in, not real
  transport physics.
