"""
FishMotilDB — A curated database and analysis toolkit for fish sperm motility curves.

Modules:
    io       — Data loading, validation, and schema enforcement
    models   — Curve fitting (exponential decay, Weibull, segmented linear)
    plotting — Standardised motility curve visualisation
    meta     — Dose-response meta-analysis utilities
"""

__version__ = "0.0.1"
__author__ = "Saheed Kolawole"

from fishmotildb.io import load_curve, load_database, validate_curve
from fishmotildb.models import (
    fit_exponential_decay,
    fit_weibull,
    fit_segmented_linear,
    compare_models,
)
from fishmotildb.plotting import (
    plot_motility_decline,
    plot_model_fit,
    plot_dose_response,
)
from fishmotildb.meta import compute_effect_size, forest_plot

__all__ = [
    "load_curve",
    "load_database",
    "validate_curve",
    "fit_exponential_decay",
    "fit_weibull",
    "fit_segmented_linear",
    "compare_models",
    "plot_motility_decline",
    "plot_model_fit",
    "plot_dose_response",
    "compute_effect_size",
    "forest_plot",
]
