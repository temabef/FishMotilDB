"""
fishmotildb.plotting — Standardised visualisation for fish sperm motility data.

Provides publication-ready plots for:
    - Motility decline curves (multi-curve overlays)
    - Model fit diagnostics (fitted curve + residuals)
    - Dose-response relationships
"""

from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fishmotildb.models import FitResult


# ── Style defaults ───────────────────────────────────────────────────

_COLORS = [
    "#2b5c8f", "#41b6c4", "#e6550d", "#a63603",
    "#756bb1", "#31a354", "#d62728", "#ff7f0e",
    "#9467bd", "#8c564b", "#e377c2", "#7f7f7f",
]

_DEFAULT_FIGSIZE = (9, 6)
_DEFAULT_DPI = 300


def _style_axes(ax: plt.Axes, xlabel: str, ylabel: str, title: str = "") -> None:
    """Apply consistent styling to axes."""
    ax.set_xlabel(xlabel, fontsize=11, fontweight="bold")
    ax.set_ylabel(ylabel, fontsize=11, fontweight="bold")
    if title:
        ax.set_title(title, fontsize=12, fontweight="bold", pad=12)
    ax.grid(True, linestyle="--", alpha=0.4, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


# ── Motility Decline Curves ─────────────────────────────────────────


def plot_motility_decline(
    df: pd.DataFrame,
    group_by: str = "treatment_name",
    title: str = "Sperm Motility Decline",
    figsize: tuple[float, float] = _DEFAULT_FIGSIZE,
    save_path: str | None = None,
) -> plt.Figure:
    """
    Plot motility decline curves grouped by a metadata field.

    Parameters
    ----------
    df : pd.DataFrame
        Database DataFrame (from load_database()).
    group_by : str
        Column to group curves by (e.g., 'treatment_name', 'species_latin').
    title : str
        Plot title.
    figsize : tuple
        Figure size.
    save_path : str or None
        If provided, save the figure to this path.

    Returns
    -------
    matplotlib.figure.Figure
    """
    fig, ax = plt.subplots(figsize=figsize, dpi=_DEFAULT_DPI)

    groups = df.groupby(group_by)
    for i, (name, group) in enumerate(groups):
        color = _COLORS[i % len(_COLORS)]
        for _, row in group.iterrows():
            tp = row["time_points"]
            mp = row["motility_pct"]
            # Handle JSON-encoded strings from compiled CSV
            if isinstance(tp, str):
                import json
                tp = json.loads(tp)
                mp = json.loads(mp)
            ax.plot(tp, mp, color=color, alpha=0.6, linewidth=1.2)
        # Legend entry (one per group)
        ax.plot([], [], color=color, linewidth=2, label=name)

    _style_axes(ax, "Time", "Motility (%)", title)
    ax.set_ylim(-5, 105)
    ax.legend(framealpha=0.9, fontsize=9)

    plt.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return fig


# ── Model Fit Diagnostics ───────────────────────────────────────────


def plot_model_fit(
    time: list[float] | np.ndarray,
    motility: list[float] | np.ndarray,
    fit_result: FitResult,
    title: str | None = None,
    figsize: tuple[float, float] = _DEFAULT_FIGSIZE,
    save_path: str | None = None,
) -> plt.Figure:
    """
    Plot observed data with fitted curve and residuals panel.

    Parameters
    ----------
    time : array-like
        Time points.
    motility : array-like
        Observed motility.
    fit_result : FitResult
        Result from a fitting function.
    title : str or None
        Plot title. Defaults to model name.
    figsize : tuple
        Figure size.
    save_path : str or None
        If provided, save the figure.

    Returns
    -------
    matplotlib.figure.Figure
    """
    t = np.asarray(time)
    m = np.asarray(motility)
    title = title or f"Model Fit: {fit_result.model_name}"

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=figsize, dpi=_DEFAULT_DPI,
        gridspec_kw={"height_ratios": [3, 1]}, sharex=True
    )

    # Top panel: data + fit
    ax1.scatter(t, m, color="#2b5c8f", s=50, zorder=3, label="Observed", edgecolors="white", linewidth=0.5)
    ax1.plot(t, fit_result.fitted_values, color="#e6550d", linewidth=2.5, label=fit_result.model_name, zorder=2)
    _style_axes(ax1, "", "Motility (%)", title)
    ax1.set_ylim(-5, 105)
    ax1.legend(fontsize=10, framealpha=0.9)

    # Stats annotation
    stats_text = f"R² = {fit_result.r_squared:.4f}\nAIC = {fit_result.aic:.1f}"
    ax1.text(
        0.97, 0.95, stats_text,
        transform=ax1.transAxes, ha="right", va="top",
        fontsize=10, fontfamily="monospace",
        bbox=dict(boxstyle="round,pad=0.4", fc="#f7f7f7", ec="#cccccc", lw=1),
    )

    # Bottom panel: residuals
    ax2.stem(t, fit_result.residuals, linefmt="#756bb1", markerfmt="o", basefmt="k-")
    ax2.axhline(0, color="black", linewidth=0.8)
    _style_axes(ax2, "Time", "Residuals")

    plt.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return fig


# ── Dose-Response ────────────────────────────────────────────────────


def plot_dose_response(
    doses: list[float] | np.ndarray,
    responses: list[float] | np.ndarray,
    fit_result: FitResult | None = None,
    xlabel: str = "Concentration",
    ylabel: str = "Motility (%)",
    title: str = "Dose-Response Relationship",
    figsize: tuple[float, float] = _DEFAULT_FIGSIZE,
    save_path: str | None = None,
) -> plt.Figure:
    """
    Plot a dose-response relationship with optional fitted curve.

    Parameters
    ----------
    doses : array-like
        Treatment concentrations.
    responses : array-like
        Response values (e.g., motility %).
    fit_result : FitResult or None
        Optional fitted dose-response model.
    xlabel, ylabel, title : str
        Axis and title labels.
    figsize : tuple
        Figure size.
    save_path : str or None
        If provided, save the figure.

    Returns
    -------
    matplotlib.figure.Figure
    """
    fig, ax = plt.subplots(figsize=figsize, dpi=_DEFAULT_DPI)

    d = np.asarray(doses)
    r = np.asarray(responses)

    ax.scatter(d, r, color="#2b5c8f", s=60, zorder=3, edgecolors="white", linewidth=0.5, label="Data")

    if fit_result is not None:
        d_fine = np.linspace(d.min(), d.max(), 200)
        # Re-evaluate the fitted model on a fine grid
        ax.plot(d_fine, fit_result.fitted_values if len(fit_result.fitted_values) == 200 else np.interp(d_fine, d, fit_result.fitted_values),
                color="#e6550d", linewidth=2.5, label=fit_result.model_name, zorder=2)

    _style_axes(ax, xlabel, ylabel, title)
    ax.legend(fontsize=10, framealpha=0.9)

    plt.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return fig
