# SOC Metrics Studio — Portfolio case study

## Problem
SOC teams often report isolated KPIs without consistent definitions, denominators or caveats. This can produce misleading comparisons across teams and time periods.

## Solution
A local Python/Streamlit dashboard ingests alert and patch CSVs, validates schemas, applies filters, calculates six operational measures and visualizes weekly trends. Filtered records can be exported for follow-up analysis.

## Example questions the dashboard supports
- Does alert workload vary materially week to week?
- Are acknowledgement and containment times moving in the same direction?
- How much of the resolved alert queue is classified as false positive?
- How many phishing-report records are represented in the export?
- What share of due patch records were completed by their due date?

## Insights to look for
The synthetic dataset is illustrative, not evidence about a real SOC. A falling average response time can hide a long tail of delayed cases. A high false-positive rate can reflect detection tuning, classification practice or the mix of alerts. Patch SLA compliance needs to be segmented by severity, asset criticality, exposure and approved exceptions.

## Limitations
Metrics are operational indicators, not proof of security effectiveness. They do not directly measure detection coverage, attacker dwell time, business impact, control quality, asset exposure, user reporting culture or adversary adaptation. Team comparisons may be unfair when alert mix, staffing, tooling, business hours and case complexity differ. Mean values are sensitive to outliers.

## Responsible use
Use metrics with incident reviews, threat-informed coverage assessments, control validation, vulnerability exposure and qualitative analyst feedback. Do not use these values as standalone employee scorecards.

## Stack
Python, Pandas, Streamlit, Plotly, Pytest and CSV.
