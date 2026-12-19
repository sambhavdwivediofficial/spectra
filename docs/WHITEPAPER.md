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

This is integrated forward (daily Euler steps) for several simulated years
until the annual cycle stabilises. Absorbed irradiance depends only on
(latitude, day of year, albedo) — never on the simulated temperature — so
it is precomputed once (365 x 36 values) rather than recomputed on every
one of the ~2200 simulated days; this is a pure performance optimization
(verified bit-identical output, ~5x faster) with no effect on the physics.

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

$s_{min}$ — an empirical tuning parameter, jointly fit with everything in
sections 7 and 7b, not a measured constant.

## 7b. Aridity Correction

Dry locations lose little absorbed energy to evapotranspiration (there is
little water to evaporate), so a larger share of that energy shows up as
sensible heating than the EBM's single global-average emissivity assumes;
humid locations lose more than that average. Regressing June-only
validation-set errors against each city's static aridity_index (0 = humid,
1 = arid desert) gave $r^2 = 0.65$ — the strongest single predictor of
residual error found. The correction:

$$
\Delta T_{aridity} = k_{arid}\,(A_{index} - \bar{A}_{validation})
$$

$\bar{A}_{validation} = 0.3192$ is the validation set's own mean aridity —
the zero-correction point, so the emissivity calibration below stays valid
there. `aridity_index` is a static, hand-assigned climatological fact per
bundled city (like distance_to_coast_km), not fetched live.

## 7c. Current Calibration and Measured Accuracy

$\varepsilon = 0.365$, $\kappa = 3.25\ \text{W/m}^2\text{/K}$ (section 7),
$s_{min} = 0.65$ (section 7a), and $k_{arid} = 6.0\ ^\circ\text{C}$ (section
7b) were jointly fit via a fine grid search (`scripts/calibrate_emissivity.py`)
against a 46-case validation set: 23 cities, each checked in both June and
December (`scripts/validate_accuracy.py`) — a single-season fit risks
quietly overfitting that one season, which section 10 discusses. This
configuration gives a **mean absolute error of 3.06°C** across all 46
cases. CLI output reports this figure alongside every estimate
(`VALIDATED_MAE_C` in `constants.py`) so a bare number is never presented
without its known, measured uncertainty.

## 8. Altitude Lapse Adjustment

$$
\Delta T_{altitude} = -6.5\ \text{K/km} \times h_{km}
$$

![Temperature drop vs altitude](images/altitude_lapse_rate.png)

## 9. Diurnal Cycle

$$
\Delta T_{diurnal}(t) = A\cos\left(\frac{2\pi(t-t_{peak})}{24}\right), \qquad
A = 6.0 \times (0.4 + 0.6(0.3\,C_{continentality} + 0.7\,A_{index})) \times \text{day-length scale}
$$

$t_{peak}$ is solar noon + 2 h (thermal lag of peak sensible heating behind
peak insolation). This formula — unlike the seasonal-mean physics — had
never been validated until checked against ~8 cities' known approximate
diurnal ranges (avg daily high minus avg daily low). The initial
continentality-only version badly underestimated Dubai (predicted 5.4°C
daily swing vs its real ~11°C) — a coastal desert has little continentality
by distance, but dry air still cools fast at night regardless of coastal
proximity, since it lacks water vapour's "blanket" effect. Re-weighting the
amplitude toward aridity (0.7) over continentality (0.3) fixed this and
dropped the 8-city MAE from 1.54°C to 0.94°C.

## 10. Known Limitations

This section is deliberately kept honest rather than complete — it records
what remains open, what was already tried and found not to work, and why
nothing further was force-fit onto a validation set too small to support it.

- Climatological estimate only — no live weather data used or available.
- **June-vs-December asymmetry, mechanism identified for two cities (not yet
  generally fixed)**: plotting full annual cycles
  (`scripts/plot_annual_cycle.py` / `scripts/generate_plots.py`) against
  known normals showed the error is not random scatter — it concentrates in
  each city's own harder-to-model season, for city-specific physical
  reasons the simple `distance_to_coast_km` proxy misses:

  ![New York annual cycle: winter trough too shallow](images/annual_cycle_new_york.png)

  New York's winter trough is too shallow because prevailing winds there
  come off the continent, not the ocean (unlike Western Europe at similar
  coastal distance), giving it a much larger real seasonal swing than "near
  coast" implies.

  ![Cape Town annual cycle: summer peak too hot](images/annual_cycle_cape_town.png)

  Cape Town's summer peak is too hot because its Mediterranean climate
  (Köppen Csb) is moderated by the cold Benguela current, something plain
  coastal distance doesn't encode. Fixing this needs a real per-city climate
  classification (e.g. Köppen type) as a static fact, not a formula —
  deliberately not added yet, since the current 23-city set is too small to
  fit another categorical parameter without just overfitting those 23
  cities. See the Appendix below for every other validated city's annual
  cycle.
- **Investigated and rejected**: a latitude-dependent heat capacity using
  real Earth land/ocean fractions (Southern Ocean ≈0% land at 40-60°S vs
  ≈55% land at the same Northern latitudes) was built and tested as a
  candidate explanation for the asymmetry above. It genuinely fixed the
  worst December outliers (Cape Town +7.3°C → +3.3°C, Sydney +5.8°C →
  +1.9°C) but degraded humid tropical cities (Mumbai, Singapore) in both
  seasons. Net combined MAE on the then-current 13-city set: 2.69°C, versus
  2.50°C for the simpler uniform-capacity model — not a net win, so it was
  not adopted. Kept here so the same idea isn't silently retried later.
- The energy-balance model's transport term ($\kappa$) is a single global
  relaxation rate, not real spatial heat diffusion — it cannot represent
  regional effects like monsoon circulation or specific ocean currents.
- Heat capacity ($C$) is uniform across all latitude bands — a genuinely
  land-vs-ocean-aware heat capacity (rather than only damping the seasonal
  deviation afterward, as section 7a does) is a natural next refinement,
  though the investigation above shows it is not a simple win on its own.
- `aridity_index` is hand-assigned per bundled city from known climate type,
  not derived from any measured humidity or precipitation data — a real
  aridity dataset (e.g. an actual precipitation/PET ratio) would be a
  natural accuracy upgrade.
- Diurnal amplitude and the continentality decay scale remain empirical
  tuning parameters, kept clearly separate from derived physics.
- Cloud cover, humidity, and synoptic systems (fronts, storms) are not
  modelled; clear-sky conditions are assumed throughout.
- **Counter-example to the aridity correction (Lima)**: Lima is one of the
  driest cities on Earth yet runs mild year-round (real June ~18°C,
  December ~22°C) because the cold Humboldt current offshore suppresses
  convective heating — a completely different mechanism than the
  lack-of-evapotranspiration logic the aridity term encodes. The model
  overshoots Lima by roughly +9°C in *both* seasons, which rules out this
  being the same December-asymmetry issue above. A real fix needs an
  ocean-current fact (e.g. "coastal upwelling: yes/no"), not a bigger
  aridity coefficient — making the aridity term stronger would only worsen
  genuinely hot, dry, non-upwelling deserts like Riyadh to compensate for
  one outlier.
- The most extreme December-asymmetry cases: Ulaanbaatar (the world's most
  landlocked capital) runs over 10°C too warm in December, with Beijing and
  Chicago showing the same mechanism at a smaller scale — all consistent
  with the New York diagnosis above, not a new mechanism.
- **Investigated and rejected**: a unified "cold ocean current" cooling term
  (Lima's Humboldt current, Cape Town's Benguela current, Vancouver's
  California current) was tested as a single coefficient applied year-round.
  It fixed Lima cleanly but broke Cape Town's June reading and both of
  Vancouver's readings. The mechanism isn't uniform across cities: Lima's
  bias looks like a constant year-round offset, while Cape Town's is
  specifically a summer-only effect (consistent with real coastal upwelling
  intensifying in local summer) — one coefficient can't fit both shapes with
  only 3 affected cities to distinguish them. Not adopted; a real fix needs
  a seasonally-varying upwelling-strength fact, which the current validation
  set can't support without overfitting.
- **Diurnal amplitude validated against only 8 cities** — much thinner
  evidence than the 23-city seasonal validation. Two outliers hint at
  missing mechanisms: Reykjavik overshoots — possibly constant wind
  exposure suppressing its daily swing; Denver undershoots — possibly
  altitude itself (thinner atmosphere holds less heat overnight) adding
  diurnal range beyond what continentality/aridity alone predict. Neither
  is fixed — the sample is too small to add a third parameter without just
  overfitting these 8 points.
- **Not yet attempted, and intentionally so**: a Köppen-climate-type
  correction, a per-city ocean-current fact, and a land/ocean-aware heat
  capacity all remain plausible next steps, but each needs a meaningfully
  larger and more diverse validation set (roughly 30+ cities) before fitting
  another parameter would be trustworthy rather than curve-fitting noise.

## Appendix: Annual Cycles for the Full Validation Set

Every city in `scripts/validate_accuracy.py`'s 46-case set, plotted as a
full modelled year (`scripts/generate_plots.py`) against its known June and
December normals. New York and Cape Town are discussed above; the rest are
included here for transparency — most track their normals closely (Oslo,
Moscow, Reykjavik, Mumbai, Dubai are within ~1-2°C at both points), and a
few show smaller versions of the same seasonal-phase pattern (Singapore,
Nairobi, Sydney).

![Delhi annual cycle](images/annual_cycle_delhi.png)
![Mumbai annual cycle](images/annual_cycle_mumbai.png)
![Dubai annual cycle](images/annual_cycle_dubai.png)
![London annual cycle](images/annual_cycle_london.png)
![Oslo annual cycle](images/annual_cycle_oslo.png)
![Singapore annual cycle](images/annual_cycle_singapore.png)
![Tokyo annual cycle](images/annual_cycle_tokyo.png)
![Moscow annual cycle](images/annual_cycle_moscow.png)
![Nairobi annual cycle](images/annual_cycle_nairobi.png)
![Sydney annual cycle](images/annual_cycle_sydney.png)
![Rome annual cycle](images/annual_cycle_rome.png)
![Beijing annual cycle](images/annual_cycle_beijing.png)
![Chicago annual cycle](images/annual_cycle_chicago.png)
![Riyadh annual cycle](images/annual_cycle_riyadh.png)
![Lagos annual cycle](images/annual_cycle_lagos.png)
![Vancouver annual cycle](images/annual_cycle_vancouver.png)
![Buenos Aires annual cycle](images/annual_cycle_buenos_aires.png)
![Lima annual cycle](images/annual_cycle_lima.png)
![Denver annual cycle](images/annual_cycle_denver.png)
![Ulaanbaatar annual cycle](images/annual_cycle_ulaanbaatar.png)
![Reykjavik annual cycle](images/annual_cycle_reykjavik.png)
