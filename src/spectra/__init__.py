"""SPECTRA: Solar Physics-based Estimation of Climatic Temperature and Regional Atmosphere.

A physics-driven climatological temperature estimation engine that computes
expected near-surface air temperature from orbital mechanics, radiative
transfer, and atmospheric thermodynamics alone — consuming no live weather
observation or forecast data.
"""

from .estimator import TemperatureEstimate, estimate_temperature

__all__ = ["TemperatureEstimate", "estimate_temperature"]
__version__ = "0.1.0"
