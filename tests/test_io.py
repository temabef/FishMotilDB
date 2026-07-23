"""Tests for fishmotildb.io — data loading and validation."""

import json
import tempfile
from pathlib import Path

import pytest

from fishmotildb.io import CurveRecord, load_curve, load_database, validate_curve


# ── Fixtures ─────────────────────────────────────────────────────────


def _make_valid_record() -> dict:
    """Return a minimal valid curve record."""
    return {
        "curve_id": "danio_rerio_control_test2026_001",
        "species_latin": "Danio rerio",
        "species_common": "zebrafish",
        "treatment_category": "control",
        "treatment_name": "none",
        "motility_method": "CASA",
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": [0, 10, 20, 30, 60],
        "motility_pct": [95.0, 82.0, 61.0, 40.0, 12.0],
        "motility_type": "total",
        "source_doi": "10.1234/test.2026.001",
        "source_figure": "Fig. 1A",
        "extraction_method": "tabular",
        "curator": "test_suite",
        "quality_flag": "verified",
    }


@pytest.fixture
def valid_record():
    return _make_valid_record()


@pytest.fixture
def valid_json_file(tmp_path):
    data = _make_valid_record()
    path = tmp_path / "test_curve.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


# ── validate_curve ───────────────────────────────────────────────────


class TestValidateCurve:
    def test_valid_record_passes(self, valid_record):
        errors = validate_curve(valid_record)
        assert errors == [], f"Unexpected errors: {errors}"

    def test_missing_required_field(self, valid_record):
        del valid_record["species_latin"]
        errors = validate_curve(valid_record)
        assert len(errors) > 0
        assert any("species_latin" in e for e in errors)

    def test_invalid_enum_value(self, valid_record):
        valid_record["treatment_category"] = "magic_potion"
        errors = validate_curve(valid_record)
        assert len(errors) > 0

    def test_motility_out_of_range(self, valid_record):
        valid_record["motility_pct"] = [95.0, 110.0, 61.0]
        valid_record["time_points"] = [0, 10, 20]
        errors = validate_curve(valid_record)
        assert len(errors) > 0

    def test_too_few_time_points(self, valid_record):
        valid_record["time_points"] = [0]
        valid_record["motility_pct"] = [95.0]
        errors = validate_curve(valid_record)
        assert len(errors) > 0

    def test_additional_properties_rejected(self, valid_record):
        valid_record["secret_field"] = "should_not_be_here"
        errors = validate_curve(valid_record)
        assert len(errors) > 0

    def test_curve_record_dataclass_validates(self, valid_record):
        record = CurveRecord(**valid_record)
        errors = validate_curve(record)
        assert errors == []

    def test_optional_fields_nullable(self, valid_record):
        valid_record["temperature_c"] = None
        valid_record["osmolality_mosm"] = None
        valid_record["ph"] = None
        errors = validate_curve(valid_record)
        assert errors == []


# ── load_curve ───────────────────────────────────────────────────────


class TestLoadCurve:
    def test_load_valid_file(self, valid_json_file):
        curve = load_curve(valid_json_file)
        assert isinstance(curve, CurveRecord)
        assert curve.species_latin == "Danio rerio"
        assert len(curve.time_points) == 5

    def test_load_missing_file(self):
        with pytest.raises(FileNotFoundError):
            load_curve("/nonexistent/path/curve.json")

    def test_load_invalid_data(self, tmp_path):
        bad_data = {"curve_id": "bad"}  # Missing many required fields
        path = tmp_path / "bad_curve.json"
        path.write_text(json.dumps(bad_data), encoding="utf-8")
        with pytest.raises(ValueError, match="Validation errors"):
            load_curve(path)


# ── load_database ────────────────────────────────────────────────────


class TestLoadDatabase:
    def test_load_from_directory(self, tmp_path):
        # Write 3 valid curve files
        for i in range(3):
            record = _make_valid_record()
            record["curve_id"] = f"test_curve_{i:03d}"
            path = tmp_path / f"curve_{i}.json"
            path.write_text(json.dumps(record), encoding="utf-8")

        df = load_database(tmp_path)
        assert len(df) == 3
        assert "species_latin" in df.columns

    def test_load_empty_directory(self, tmp_path):
        df = load_database(tmp_path)
        assert len(df) == 0

    def test_load_nonexistent_directory(self):
        df = load_database("/nonexistent/dir")
        assert len(df) == 0

    def test_skips_invalid_files(self, tmp_path):
        # One valid, one invalid
        valid = _make_valid_record()
        (tmp_path / "good.json").write_text(json.dumps(valid), encoding="utf-8")
        (tmp_path / "bad.json").write_text('{"broken": true}', encoding="utf-8")

        df = load_database(tmp_path)
        assert len(df) == 1
