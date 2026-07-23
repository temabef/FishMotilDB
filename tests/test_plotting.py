"""Tests for fishmotildb.plotting — visualisation functions."""

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for testing

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from fishmotildb.models import fit_exponential_decay
from fishmotildb.plotting import plot_dose_response, plot_model_fit, plot_motility_decline


class TestPlotMotilityDecline:
    def test_creates_figure(self):
        df = pd.DataFrame({
            "treatment_name": ["control", "control", "antioxidant", "antioxidant"],
            "time_points": [[0, 30, 60], [0, 30, 60], [0, 30, 60], [0, 30, 60]],
            "motility_pct": [[90, 60, 20], [85, 55, 15], [92, 70, 40], [88, 65, 35]],
        })
        fig = plot_motility_decline(df)
        assert isinstance(fig, plt.Figure)
        plt.close(fig)

    def test_saves_to_file(self, tmp_path):
        df = pd.DataFrame({
            "treatment_name": ["control"],
            "time_points": [[0, 30, 60]],
            "motility_pct": [[90, 60, 20]],
        })
        save_path = tmp_path / "test_plot.png"
        fig = plot_motility_decline(df, save_path=str(save_path))
        assert save_path.exists()
        plt.close(fig)


class TestPlotModelFit:
    def test_creates_figure(self):
        t = [0, 10, 20, 30, 60, 90, 120]
        m = [95, 82, 61, 45, 18, 5, 1]
        result = fit_exponential_decay(t, m)
        fig = plot_model_fit(t, m, result)
        assert isinstance(fig, plt.Figure)
        plt.close(fig)


class TestPlotDoseResponse:
    def test_creates_figure(self):
        doses = [0, 0.1, 0.5, 1.0, 2.0, 5.0]
        responses = [40, 55, 70, 75, 60, 30]
        fig = plot_dose_response(doses, responses)
        assert isinstance(fig, plt.Figure)
        plt.close(fig)
