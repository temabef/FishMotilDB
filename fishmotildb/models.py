"""
fishmotildb.models — Curve fitting for fish sperm motility decline data.

Supports:
    - Exponential decay: M(t) = M0 * exp(-k * t)
    - Weibull decay:     M(t) = M0 * exp(-(t / λ)^κ)
    - Segmented linear:  Two-piece linear with a breakpoint

Each fitting function returns a FitResult dataclass containing parameters,
confidence intervals, goodness-of-fit metrics, and residuals.
"""

from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import curve_fit
from scipy.stats import t as t_dist


@dataclass
class FitResult:
    """Container for curve fitting results."""

    model_name: str
    parameters: dict[str, float]
    parameter_ci: dict[str, tuple[float, float]]
    r_squared: float
    aic: float
    bic: float
    residuals: np.ndarray
    fitted_values: np.ndarray
    n_params: int
    n_points: int

    def summary(self) -> str:
        """Human-readable summary of the fit."""
        lines = [
            f"Model: {self.model_name}",
            f"R² = {self.r_squared:.4f}",
            f"AIC = {self.aic:.2f}  |  BIC = {self.bic:.2f}",
            f"N points = {self.n_points}  |  N params = {self.n_params}",
            "Parameters:",
        ]
        for name, val in self.parameters.items():
            lo, hi = self.parameter_ci[name]
            lines.append(f"  {name} = {val:.4f}  (95% CI: {lo:.4f} – {hi:.4f})")
        return "\n".join(lines)

    def __repr__(self) -> str:
        return self.summary()


def _compute_metrics(
    y_obs: np.ndarray,
    y_fit: np.ndarray,
    n_params: int,
) -> tuple[float, float, float, np.ndarray]:
    """Compute R², AIC, BIC, and residuals."""
    residuals = y_obs - y_fit
    ss_res = np.sum(residuals**2)
    ss_tot = np.sum((y_obs - np.mean(y_obs)) ** 2)
    r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

    n = len(y_obs)
    # AIC and BIC using residual sum of squares
    if ss_res > 0 and n > n_params:
        aic = n * np.log(ss_res / n) + 2 * n_params
        bic = n * np.log(ss_res / n) + n_params * np.log(n)
    else:
        aic = float("inf")
        bic = float("inf")

    return r_squared, aic, bic, residuals


def _confidence_intervals(
    popt: np.ndarray,
    pcov: np.ndarray,
    n_points: int,
    alpha: float = 0.05,
) -> list[tuple[float, float]]:
    """Compute confidence intervals from covariance matrix."""
    dof = max(1, n_points - len(popt))
    t_val = t_dist.ppf(1 - alpha / 2, dof)

    intervals = []
    for i, (val, var) in enumerate(zip(popt, np.diag(pcov))):
        se = np.sqrt(max(0, var))
        intervals.append((val - t_val * se, val + t_val * se))
    return intervals


# ── Exponential Decay ────────────────────────────────────────────────


def _exp_decay(t: np.ndarray, m0: float, k: float) -> np.ndarray:
    """Exponential decay: M(t) = M0 * exp(-k * t)"""
    return m0 * np.exp(-k * t)


def fit_exponential_decay(
    time: list[float] | np.ndarray,
    motility: list[float] | np.ndarray,
) -> FitResult:
    """
    Fit an exponential decay model to motility time-course data.

    Model: M(t) = M0 * exp(-k * t)

    Parameters
    ----------
    time : array-like
        Time points.
    motility : array-like
        Motility percentages at each time point.

    Returns
    -------
    FitResult
        Fitted parameters, statistics, and residuals.
    """
    t = np.asarray(time, dtype=float)
    m = np.asarray(motility, dtype=float)

    # Initial guess: M0 = max motility, k from half-life estimate
    m0_guess = max(m.max(), 1.0)
    k_guess = 0.05

    popt, pcov = curve_fit(
        _exp_decay,
        t,
        m,
        p0=[m0_guess, k_guess],
        bounds=([0, 0], [100, np.inf]),
        maxfev=10000,
    )

    fitted = _exp_decay(t, *popt)
    r2, aic, bic, residuals = _compute_metrics(m, fitted, n_params=2)
    cis = _confidence_intervals(popt, pcov, len(t))

    return FitResult(
        model_name="Exponential Decay",
        parameters={"M0": popt[0], "k": popt[1]},
        parameter_ci={"M0": cis[0], "k": cis[1]},
        r_squared=r2,
        aic=aic,
        bic=bic,
        residuals=residuals,
        fitted_values=fitted,
        n_params=2,
        n_points=len(t),
    )


# ── Weibull Decay ────────────────────────────────────────────────────


def _weibull_decay(t: np.ndarray, m0: float, lam: float, kappa: float) -> np.ndarray:
    """Weibull decay: M(t) = M0 * exp(-(t / λ)^κ)"""
    return m0 * np.exp(-((t / lam) ** kappa))


def fit_weibull(
    time: list[float] | np.ndarray,
    motility: list[float] | np.ndarray,
) -> FitResult:
    """
    Fit a Weibull decay model to motility time-course data.

    Model: M(t) = M0 * exp(-(t / λ)^κ)

    Parameters
    ----------
    time : array-like
        Time points.
    motility : array-like
        Motility percentages at each time point.

    Returns
    -------
    FitResult
        Fitted parameters, statistics, and residuals.
    """
    t = np.asarray(time, dtype=float)
    m = np.asarray(motility, dtype=float)

    m0_guess = max(m.max(), 1.0)
    lam_guess = t[len(t) // 2] if len(t) > 1 else 30.0
    kappa_guess = 1.0

    popt, pcov = curve_fit(
        _weibull_decay,
        t,
        m,
        p0=[m0_guess, lam_guess, kappa_guess],
        bounds=([0, 0.01, 0.01], [100, np.inf, 10]),
        maxfev=10000,
    )

    fitted = _weibull_decay(t, *popt)
    r2, aic, bic, residuals = _compute_metrics(m, fitted, n_params=3)
    cis = _confidence_intervals(popt, pcov, len(t))

    return FitResult(
        model_name="Weibull Decay",
        parameters={"M0": popt[0], "lambda": popt[1], "kappa": popt[2]},
        parameter_ci={"M0": cis[0], "lambda": cis[1], "kappa": cis[2]},
        r_squared=r2,
        aic=aic,
        bic=bic,
        residuals=residuals,
        fitted_values=fitted,
        n_params=3,
        n_points=len(t),
    )


# ── Segmented Linear ────────────────────────────────────────────────


def _segmented_linear(
    t: np.ndarray, m0: float, slope1: float, breakpoint: float, slope2: float
) -> np.ndarray:
    """Two-piece linear model with a breakpoint."""
    y = np.where(
        t <= breakpoint,
        m0 + slope1 * t,
        m0 + slope1 * breakpoint + slope2 * (t - breakpoint),
    )
    return y


def fit_segmented_linear(
    time: list[float] | np.ndarray,
    motility: list[float] | np.ndarray,
) -> FitResult:
    """
    Fit a segmented (piecewise) linear model to motility data.

    Model: Two linear segments joined at a breakpoint.

    Parameters
    ----------
    time : array-like
        Time points.
    motility : array-like
        Motility percentages at each time point.

    Returns
    -------
    FitResult
        Fitted parameters, statistics, and residuals.
    """
    t = np.asarray(time, dtype=float)
    m = np.asarray(motility, dtype=float)

    m0_guess = m[0] if len(m) > 0 else 90.0
    bp_guess = (t.min() + t.max()) / 2
    slope_guess = -(m[0] - m[-1]) / (t[-1] - t[0]) if len(t) > 1 else -1.0

    try:
        popt, pcov = curve_fit(
            _segmented_linear,
            t,
            m,
            p0=[m0_guess, slope_guess, bp_guess, slope_guess * 0.3],
            bounds=(
                [0, -np.inf, t.min(), -np.inf],
                [100, 0, t.max(), 0],
            ),
            maxfev=10000,
        )
    except RuntimeError:
        # Fallback: simple linear fit
        popt = np.array([m0_guess, slope_guess, bp_guess, slope_guess])
        pcov = np.eye(4) * 1e6

    fitted = _segmented_linear(t, *popt)
    r2, aic, bic, residuals = _compute_metrics(m, fitted, n_params=4)
    cis = _confidence_intervals(popt, pcov, len(t))

    return FitResult(
        model_name="Segmented Linear",
        parameters={
            "M0": popt[0],
            "slope1": popt[1],
            "breakpoint": popt[2],
            "slope2": popt[3],
        },
        parameter_ci={
            "M0": cis[0],
            "slope1": cis[1],
            "breakpoint": cis[2],
            "slope2": cis[3],
        },
        r_squared=r2,
        aic=aic,
        bic=bic,
        residuals=residuals,
        fitted_values=fitted,
        n_params=4,
        n_points=len(t),
    )


# ── Model Comparison ─────────────────────────────────────────────────


@dataclass
class ModelComparison:
    """Results of comparing multiple models on the same data."""

    results: list[FitResult]
    best_model: str
    ranking: list[dict[str, float]]

    def summary(self) -> str:
        lines = ["Model Comparison (ranked by AIC):", ""]
        for i, entry in enumerate(self.ranking):
            marker = " ← best" if i == 0 else ""
            lines.append(
                f"  {i + 1}. {entry['model']:20s}  AIC={entry['aic']:8.2f}  "
                f"BIC={entry['bic']:8.2f}  R²={entry['r_squared']:.4f}{marker}"
            )
        return "\n".join(lines)

    def __repr__(self) -> str:
        return self.summary()


def compare_models(
    time: list[float] | np.ndarray,
    motility: list[float] | np.ndarray,
) -> ModelComparison:
    """
    Fit all available models and rank them by AIC.

    Parameters
    ----------
    time : array-like
        Time points.
    motility : array-like
        Motility percentages.

    Returns
    -------
    ModelComparison
        All fit results with AIC/BIC ranking.
    """
    fitters = [fit_exponential_decay, fit_weibull, fit_segmented_linear]
    results = []

    for fitter in fitters:
        try:
            result = fitter(time, motility)
            results.append(result)
        except Exception as e:
            print(f"Warning: {fitter.__name__} failed — {e}")

    # Rank by AIC
    results.sort(key=lambda r: r.aic)
    ranking = [
        {
            "model": r.model_name,
            "aic": r.aic,
            "bic": r.bic,
            "r_squared": r.r_squared,
        }
        for r in results
    ]

    best = results[0].model_name if results else "none"
    return ModelComparison(results=results, best_model=best, ranking=ranking)
