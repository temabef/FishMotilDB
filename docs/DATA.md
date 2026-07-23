# FishMotilDB — Data Curation Methodology

This document describes how motility curves in FishMotilDB are collected, digitised, validated, and quality-controlled. It is intended as a companion to the dataset for reproducibility and for potential data paper submission.

## Scope

### Species
Initial scope: **[TO BE DEFINED — insert your chosen MVP species here]**

### Treatment Categories
Initial scope: **[TO BE DEFINED — insert your chosen treatment category]**

### Inclusion Criteria

A paper is included if it:
1. Reports fish sperm motility as a percentage over time (time-course data)
2. Provides at least 2 time points (not just a single endpoint)
3. Includes sufficient metadata to populate required schema fields (species, treatment, measurement method)
4. Is published in a peer-reviewed journal with a DOI

### Exclusion Criteria

A paper is excluded if:
1. Motility is reported only as a categorical score (e.g., "good/fair/poor")
2. No time-course graph is available (only single time-point data)
3. The graph is too low-resolution to digitise reliably
4. Species identification is ambiguous

## Data Extraction Protocol

### From Published Figures (WebPlotDigitizer)

1. Open the figure in [WebPlotDigitizer](https://automeris.io/WebPlotDigitizer/) (v4.x)
2. Set the axes: X = time, Y = motility %
3. Use "Automatic Extraction" with averaging for bar charts, or "Manual" mode for scatter/line plots
4. Export x,y data pairs
5. Save as individual JSON files in `data/raw/` following the naming convention

### From Published Tables

1. Copy data directly from the table
2. Set `extraction_method` to `tabular`
3. No digitisation error — mark as `quality_flag: verified`

### From Lab Data (Author-Provided)

1. Obtain written permission from the data owner
2. Convert to schema-compliant JSON format
3. Set `extraction_method` to `author_provided`
4. Note any data processing already applied (e.g., outlier removal)

## Quality Control

### Digitisation Accuracy Check

**100% of digitised curves** are spot-checked by overlaying the extracted data points on the original figure using a Python script (`scripts/qc_overlay.py`).

Criteria for `verified` status:
- Visual alignment with the original data points
- No systematic offset in either axis
- RMSE < 2% motility (for inter-rater reliability checks)

### Inter-Rater Reliability

A subset of **15 curves** is independently digitised by a second rater.
- Agreement is quantified as RMSE between the two digitisations
- Target: RMSE < 2% motility
- Results are reported in the data paper

### Quality Flags

| Flag | Meaning |
|------|---------|
| `verified` | Overlay checked and passed; or extracted from tabular data |
| `unverified` | Not yet quality-checked (acceptable for internal use) |
| `low_confidence` | Overlay showed poor alignment, or source figure was low-resolution |

## Metadata Standards

All required fields are defined in [`schema/curve_schema.json`](../schema/curve_schema.json).

### Naming Convention for Curve Files

```
{species_latin}_{treatment_name}_{doi_suffix}_{year}_{curve_number}.json
```

Example: `danio_rerio_vitaminE_aquaculture2024_001.json`

- Species in lowercase with underscores
- Treatment name simplified (no spaces or special characters)
- DOI suffix: last segment of the DOI or journal abbreviation
- Year: publication year
- Curve number: 3-digit zero-padded

## Copyright Note

Digitised data points represent factual measurements and are not copyrightable expressions. FishMotilDB does **not** reproduce original figures from published papers. All data is derived from published works and attributed via DOI. The compiled dataset is released under [CC-BY 4.0](../LICENSE-DATA).

## Literature Search Records

Search strategies, screening results, and PRISMA flow diagrams for each systematic search are documented in `docs/searches/` (created during Phase 1).

---

*Last updated: July 2026*
