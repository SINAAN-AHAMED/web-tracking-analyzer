# Web Tracking Analyzer

A small project that:

1. Uses Playwright to visit a set of websites.
2. Measures request counts, third-party request counts, and estimated tracking density.
3. Writes results to `output.csv`.
4. Uses pandas + matplotlib to visualize metrics (see `analysis.py`).

> Note: This tool makes real network requests. Third-party classification is based on base-domain comparison.

## Requirements

- Python 3.9+

## Setup

1. Create a virtual environment (recommended).
2. Install dependencies:

```bash
pip install -r requirements.txt
python -m playwright install
```

## Run the analyzer

This will generate `output.csv` in the project folder.

```bash
python tracking_analyzer.py
```

## Run the analysis/plots

This opens matplotlib windows.

```bash
python analysis.py
```

## GitHub

Generated artifacts like `output.csv` and plots (`*.png`) are ignored via `.gitignore`.
