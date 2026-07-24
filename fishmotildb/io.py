"""
fishmotildb.io — Data loading, validation, and schema enforcement.

This module handles reading individual curve files and the compiled database,
validating records against the JSON Schema contract, and converting between
formats.
"""

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import pandas as pd
from jsonschema import Draft202012Validator, ValidationError

# Resolve paths relative to package root
_PACKAGE_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _PACKAGE_DIR.parent
_SCHEMA_PATH = _PROJECT_ROOT / "schema" / "curve_schema.json"
_DATA_RAW_DIR = _PROJECT_ROOT / "data" / "raw"
_DATA_COMPILED_DIR = _PROJECT_ROOT / "data" / "compiled"


@dataclass
class CurveRecord:
    """A single fish sperm motility time-course curve with metadata."""

    curve_id: str
    species_latin: str
    species_common: str
    treatment_category: str
    treatment_name: str
    motility_method: str
    sperm_state: str
    time_unit: str
    time_points: list[float]
    motility_pct: list[float]
    motility_type: str
    source_doi: str
    source_figure: str
    extraction_method: str
    curator: str
    quality_flag: str
    source_authors: Optional[str] = None
    source_year: Optional[int] = None
    treatment_conc: float | None = None
    treatment_conc_unit: str | None = None
    activation_medium: str | None = None
    temperature_c: float | None = None
    osmolality_mosm: float | None = None
    ph: float | None = None
    notes: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to a plain dictionary (JSON-serialisable)."""
        return {k: v for k, v in self.__dict__.items() if v is not None}


def _load_schema() -> dict:
    """Load the JSON Schema from disk."""
    with open(_SCHEMA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_curve(record: dict | CurveRecord) -> list[str]:
    """
    Validate a curve record against the FishMotilDB JSON Schema.

    Parameters
    ----------
    record : dict or CurveRecord
        The curve data to validate.

    Returns
    -------
    list[str]
        A list of validation error messages. Empty list means valid.
    """
    schema = _load_schema()
    validator = Draft202012Validator(schema)

    if isinstance(record, CurveRecord):
        record = record.to_dict()

    errors = sorted(validator.iter_errors(record), key=lambda e: list(e.path))
    return [
        f"{'.'.join(str(p) for p in e.absolute_path) or 'root'}: {e.message}"
        for e in errors
    ]


def load_curve(path: str | Path) -> CurveRecord:
    """
    Load a single curve from a JSON file.

    Parameters
    ----------
    path : str or Path
        Path to a JSON file containing one curve record.

    Returns
    -------
    CurveRecord
        The loaded and validated curve.

    Raises
    ------
    FileNotFoundError
        If the file does not exist.
    ValueError
        If the file fails schema validation.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Curve file not found: {path}")

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    errors = validate_curve(data)
    if errors:
        raise ValueError(
            f"Validation errors in {path.name}:\n" + "\n".join(f"  - {e}" for e in errors)
        )

    return CurveRecord(**{k: v for k, v in data.items() if k in CurveRecord.__dataclass_fields__})


def load_database(data_dir: str | Path | None = None) -> pd.DataFrame:
    """
    Load all curves from the raw data directory into a DataFrame.

    Parameters
    ----------
    data_dir : str, Path, or None
        Directory containing individual curve JSON files.
        Defaults to the package's `data/raw/` directory.

    Returns
    -------
    pd.DataFrame
        A DataFrame with one row per curve and all schema fields as columns.
    """
    if data_dir is None:
        data_dir = _DATA_RAW_DIR

    data_dir = Path(data_dir)
    if not data_dir.exists():
        return pd.DataFrame()

    records = []
    for json_file in sorted(data_dir.glob("*.json")):
        try:
            curve = load_curve(json_file)
            records.append(curve.to_dict())
        except (ValueError, json.JSONDecodeError) as e:
            print(f"Warning: Skipping {json_file.name} — {e}")

    if not records:
        return pd.DataFrame()

    return pd.DataFrame(records)


def compile_database(data_dir: str | Path | None = None, output_dir: str | Path | None = None) -> Path:
    """
    Compile all raw curve files into a single master CSV.

    Parameters
    ----------
    data_dir : str, Path, or None
        Directory containing individual curve JSON files.
    output_dir : str, Path, or None
        Directory to write the compiled CSV. Defaults to `data/compiled/`.

    Returns
    -------
    Path
        Path to the compiled CSV file.
    """
    if output_dir is None:
        output_dir = _DATA_COMPILED_DIR

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = load_database(data_dir)
    output_path = output_dir / "fishmotildb_compiled.csv"

    # For CSV, convert list columns to JSON strings
    for col in ["time_points", "motility_pct"]:
        if col in df.columns:
            df[col] = df[col].apply(json.dumps)

    df.to_csv(output_path, index=False)
    print(f"Compiled {len(df)} curves → {output_path}")
    return output_path
