from __future__ import annotations

import math


def diurnal_temperature_offset_c(
    local_solar_hour: float,
    day_length_hours: float,
    continentality_index: float,
    base_amplitude_c: float = 6.0,
    peak_hour_offset: float = 2.0,
) -> float:
    """Single-sinusoid daily temperature cycle about the daily mean (cf. Parton & Logan, 1981).

    Peaks `peak_hour_offset` hours after solar noon (thermal lag of sensible
    heating behind peak insolation); amplitude scales with continentality and
    day length.
    """
    peak_hour = 12.0 + peak_hour_offset
    day_length_scale = min(day_length_hours / 12.0, 1.5)
    amplitude = base_amplitude_c * (0.4 + 0.6 * continentality_index) * day_length_scale
    phase = 2.0 * math.pi * (local_solar_hour - peak_hour) / 24.0
    return amplitude * math.cos(phase)
