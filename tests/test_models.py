"""Tests for fishmotildb.models — curve fitting functions."""

import numpy as np
import pytest

from fishmotildb.models import (
    FitResult,
    ModelComparison,
    compare_models,
    fit_exponential_decay,
    fit_segmented_linear,
    fit_weibull,
)


# ── Test data ────────────────────────────────────────────────────────


def _generate_exponential_data(m0=95.0, k=0.03, noise_sd=1.0, seed=42):
    """Generate synthetic exponential decay data."""
    rng = np.random.default_rng(seed)
    t = np.array([0, 10, 20, 30, 45, 60, 90, 120])
    m = m0 * np.exp(-k * t) + rng.normal(0, noise_sd, len(t))
    m = np.clip(m, 0, 100)
    return t, m


def _generate_weibull_data(m0=92.0, lam=50.0, kappa=1.5, noise_sd=1.0, seed=42):
    """Generate synthetic Weibull decay data."""
    rng = np.random.default_rng(seed)
    t = np.array([0, 10, 20, 30, 45, 60, 90, 120])
    m = m0 * np.exp(-((t / lam) ** kappa)) + rng.normal(0, noise_sd, len(t))
    m = np.clip(m, 0, 100)
    return t, m


# ── fit_exponential_decay ────────────────────────────────────────────


class TestFitExponentialDecay:
    def test_basic_fit(self):
        t, m = _generate_exponential_data()
        result = fit_exponential_decay(t, m)

        assert isinstance(result, FitResult)
        assert result.model_name == "Exponential Decay"
        assert result.r_squared > 0.95
        assert abs(result.parameters["M0"] - 95.0) < 10
        assert abs(result.parameters["k"] - 0.03) < 0.02

    def test_returns_correct_dimensions(self):
        t, m = _generate_exponential_data()
        result = fit_exponential_decay(t, m)

        assert len(result.residuals) == len(t)
        assert len(result.fitted_values) == len(t)
        assert result.n_points == len(t)
        assert result.n_params == 2

    def test_confidence_intervals_bracket_params(self):
        t, m = _generate_exponential_data(noise_sd=0.5)
        result = fit_exponential_decay(t, m)

        for name, val in result.parameters.items():
            lo, hi = result.parameter_ci[name]
            assert lo <= val <= hi, f"CI for {name} does not bracket estimate"

    def test_noiseless_data_perfect_fit(self):
        t, m = _generate_exponential_data(noise_sd=0.0)
        result = fit_exponential_decay(t, m)
        assert result.r_squared > 0.999

    def test_accepts_lists(self):
        result = fit_exponential_decay([0, 30, 60, 90], [90, 50, 25, 10])
        assert isinstance(result, FitResult)

    def test_summary_string(self):
        t, m = _generate_exponential_data()
        result = fit_exponential_decay(t, m)
        summary = result.summary()
        assert "Exponential Decay" in summary
        assert "R²" in summary


# ── fit_weibull ──────────────────────────────────────────────────────


class TestFitWeibull:
    def test_basic_fit(self):
        t, m = _generate_weibull_data()
        result = fit_weibull(t, m)

        assert isinstance(result, FitResult)
        assert result.model_name == "Weibull Decay"
        assert result.r_squared > 0.90
        assert result.n_params == 3

    def test_handles_exponential_data(self):
        """Weibull should still fit exponential data (kappa ≈ 1)."""
        t, m = _generate_exponential_data()
        result = fit_weibull(t, m)
        assert result.r_squared > 0.90


# ── fit_segmented_linear ─────────────────────────────────────────────


class TestFitSegmentedLinear:
    def test_basic_fit(self):
        t = np.array([0, 10, 20, 30, 60, 90, 120])
        m = np.array([90, 80, 65, 50, 30, 20, 15])  # Typical decline
        result = fit_segmented_linear(t, m)

        assert isinstance(result, FitResult)
        assert result.model_name == "Segmented Linear"
        assert result.n_params == 4

    def test_fits_linear_data(self):
        t = np.array([0, 20, 40, 60, 80, 100])
        m = np.array([90, 74, 58, 42, 26, 10])  # Perfect linear
        result = fit_segmented_linear(t, m)
        assert result.r_squared > 0.85


# ── compare_models ───────────────────────────────────────────────────


class TestCompareModels:
    def test_returns_all_models(self):
        t, m = _generate_exponential_data()
        comparison = compare_models(t, m)

        assert isinstance(comparison, ModelComparison)
        assert len(comparison.results) == 3
        assert len(comparison.ranking) == 3
        assert comparison.best_model is not None

    def test_ranking_sorted_by_aic(self):
        t, m = _generate_exponential_data()
        comparison = compare_models(t, m)

        aics = [r["aic"] for r in comparison.ranking]
        assert aics == sorted(aics)

    def test_exponential_data_picks_exponential(self):
        """For clean exponential data, exponential or Weibull should win."""
        t, m = _generate_exponential_data(noise_sd=0.1)
        comparison = compare_models(t, m)
        # Exponential or Weibull should be best (Weibull subsumes exponential)
        assert comparison.best_model in ["Exponential Decay", "Weibull Decay"]

    def test_summary_string(self):
        t, m = _generate_exponential_data()
        comparison = compare_models(t, m)
        summary = comparison.summary()
        assert "Model Comparison" in summary
        assert "best" in summary
