# SOC Metrics Studio

A local-first Streamlit dashboard for SOC operational metrics from CSV files.

## Quick start

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

## Included features

- Six transparent metrics: alert volume, MTTA, MTTC, false-positive rate, phishing reports and patch SLA compliance.
- Weekly trends for alert volume, MTTA, MTTC and false-positive rate.
- Team, severity and date filters for alert records.
- Team filtering for patch records.
- CSV import and filtered CSV export.
- Synthetic sample records, data dictionary and portfolio case study.
- Unit tests for calculations, denominator behavior, filtering and weekly grouping.

## CSV inputs

See `DATA_DICTIONARY.md` for complete schemas and calculation rules. Column names are case-sensitive. Alert and patch files are separate CSVs.

## Test

```bash
pytest -q
```

## Privacy and deployment

The app is intended to run on your own machine. Uploaded CSVs are read into the Streamlit process and are not written to a database by this project. Do not expose the Streamlit server to an untrusted network. Use sanitized, authorized exports and remove direct identifiers where possible.

## Important interpretation note

These are operational indicators, not a standalone measure of security effectiveness. Pair them with incident reviews, control validation, threat-informed coverage, business impact and risk context. Avoid using them as standalone employee scorecards.
