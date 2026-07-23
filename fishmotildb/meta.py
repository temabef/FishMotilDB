"""
fishmotildb.meta — Dose-response meta-analysis utilities.

Provides:
    - Effect size computation (Hedges' g, Cohen's d)
    - Forest plot generation
    - Basic heterogeneity statistics (I², Q-test) [Phase 4]
"""

from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np


@dataclass
class EffectSize:
    """Container for a single effect size estimate."""

    label: str
    effect: float
    se: float
    ci_lower: float
    ci_upper: float
    n_control: int
    n_treatment: int

    @property
    def weight(self) -> float:
        """Inverse-variance weight."""
        return 1.0 / (self.se**2) if self.se > 0 else 0.0


def compute_effect_size(
    control: list[float] | np.ndarray,
    treatment: list[float] | np.ndarray,
    label: str = "",
    method: str = "hedges_g",
) -> EffectSize:
    """
    Compute the standardised mean difference between control and treatment groups.

    Parameters
    ----------
    control : array-like
        Motility values for the control group.
    treatment : array-like
        Motility values for the treatment group.
    label : str
        Descriptive label for this comparison (e.g., "Smith 2022, vitamin E 0.5 mM").
    method : str
        Effect size method: 'hedges_g' (default, corrected) or 'cohens_d'.

    Returns
    -------
    EffectSize
    """
    c = np.asarray(control, dtype=float)
    t = np.asarray(treatment, dtype=float)

    nc, nt = len(c), len(t)
    mc, mt = np.mean(c), np.mean(t)
    sc, st = np.std(c, ddof=1), np.std(t, ddof=1)

    # Pooled standard deviation
    pooled_sd = np.sqrt(((nc - 1) * sc**2 + (nt - 1) * st**2) / (nc + nt - 2))

    if pooled_sd == 0:
        d = 0.0
    else:
        d = (mt - mc) / pooled_sd

    # Hedges' g correction for small sample bias
    if method == "hedges_g":
        df = nc + nt - 2
        correction = 1 - (3 / (4 * df - 1)) if df > 1 else 1.0
        g = d * correction
    else:
        g = d

    # Standard error of the effect size
    se = np.sqrt((nc + nt) / (nc * nt) + g**2 / (2 * (nc + nt)))

    ci_lower = g - 1.96 * se
    ci_upper = g + 1.96 * se

    return EffectSize(
        label=label,
        effect=g,
        se=se,
        ci_lower=ci_lower,
        ci_upper=ci_upper,
        n_control=nc,
        n_treatment=nt,
    )


def forest_plot(
    effect_sizes: list[EffectSize],
    title: str = "Forest Plot",
    xlabel: str = "Standardised Mean Difference (Hedges' g)",
    figsize: tuple[float, float] = (10, None),
    save_path: str | None = None,
) -> plt.Figure:
    """
    Generate a forest plot from a list of effect sizes.

    Parameters
    ----------
    effect_sizes : list[EffectSize]
        Effect size estimates to plot.
    title : str
        Plot title.
    xlabel : str
        X-axis label.
    figsize : tuple
        Figure size. Height auto-scales if None.
    save_path : str or None
        If provided, save the figure.

    Returns
    -------
    matplotlib.figure.Figure
    """
    n = len(effect_sizes)
    height = figsize[1] if figsize[1] is not None else max(4, n * 0.6 + 2)
    fig, ax = plt.subplots(figsize=(figsize[0], height), dpi=300)

    y_positions = list(range(n))

    for i, es in enumerate(effect_sizes):
        color = "#2b5c8f"
        # Point estimate
        ax.plot(es.effect, i, "o", color=color, markersize=8, zorder=3)
        # Confidence interval
        ax.hlines(i, es.ci_lower, es.ci_upper, color=color, linewidth=2, zorder=2)
        # Label
        label_text = f"{es.label}  (g={es.effect:.2f}, 95% CI: {es.ci_lower:.2f}–{es.ci_upper:.2f})"
        ax.text(
            -0.02, i, es.label if es.label else f"Study {i + 1}",
            ha="right", va="center", fontsize=9,
            transform=ax.get_yaxis_transform(),
        )

    # Zero line (no effect)
    ax.axvline(0, color="grey", linewidth=0.8, linestyle="--", zorder=1)

    # Summary effect (fixed-effects pooled estimate)
    if len(effect_sizes) > 1:
        weights = np.array([es.weight for es in effect_sizes])
        effects = np.array([es.effect for es in effect_sizes])
        if weights.sum() > 0:
            pooled = np.sum(weights * effects) / np.sum(weights)
            pooled_se = 1.0 / np.sqrt(np.sum(weights))
            ax.axvline(pooled, color="#e6550d", linewidth=1.5, linestyle="-", alpha=0.7, label=f"Pooled = {pooled:.2f}")
            ax.legend(fontsize=9, loc="lower right")

    ax.set_yticks(y_positions)
    ax.set_yticklabels([""] * n)  # Labels drawn manually
    ax.set_xlabel(xlabel, fontsize=11, fontweight="bold")
    ax.set_title(title, fontsize=12, fontweight="bold", pad=12)
    ax.invert_yaxis()
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(left=False)

    plt.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return fig
