# Contributing to FishMotilDB

Thank you for your interest in contributing to FishMotilDB! This project aims to build the most comprehensive, standardised database of fish sperm motility curves in the world — and we need the community's help to get there.

## How You Can Contribute

### 1. Submit New Motility Curves

The most valuable contribution is adding new curves to the database. Here's how:

#### From Published Papers

1. **Find a paper** with a time-series motility graph or dose-response curve for fish sperm.
2. **Digitise the curve** using [WebPlotDigitizer](https://automeris.io/WebPlotDigitizer/) (free, web-based).
3. **Fill in the metadata** following our [data schema](schema/curve_schema.json).
4. **Save as CSV** in `data/raw/` using the naming convention:
   ```
   {species}_{treatment}_{doi_suffix}_{year}_{curve_number}.csv
   ```
   Example: `danio_rerio_vitaminE_aquaculture2024_001.csv`
5. **Submit a pull request** with your new CSV file(s).

#### From Your Own Lab Data

1. **Get permission** from your PI/supervisor to share the data.
2. **Convert to our schema format** (see `schema/curve_schema.json`).
3. **Set `extraction_method`** to `tabular` or `author_provided`.
4. **Submit a pull request**.

### 2. Report Issues

- Found a data error? [Open an issue](https://github.com/temabef/FishMotilDB/issues/new).
- Dashboard bug? [Open an issue](https://github.com/temabef/FishMotilDB/issues/new).
- Feature request? [Open an issue](https://github.com/temabef/FishMotilDB/issues/new).

### 3. Improve the Code

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/my-improvement`
3. Make your changes.
4. Run the tests: `pytest`
5. Submit a pull request.

## Data Quality Standards

All submitted curves must meet these criteria:

- **Complete metadata**: All required fields in the schema must be filled.
- **Source documented**: A valid DOI or clear source attribution is required.
- **Quality checked**: Digitised curves should be overlaid on the original figure to verify accuracy. Aim for RMSE < 2% motility.
- **Honest quality flags**: If you're uncertain about a curve's accuracy, flag it as `low_confidence`. We'd rather have honest flags than hidden errors.

## Code of Conduct

Be respectful, constructive, and collegial. We're all working towards the same goal: better science.

## Questions?

Open an issue or contact the maintainer via GitHub.
