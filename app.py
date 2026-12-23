from __future__ import annotations

from io import BytesIO
import pandas as pd
import plotly.express as px
import streamlit as st

from metrics import (
    calculate_metrics, weekly_trends, validate_alerts, validate_patches,
    filter_alerts, filter_patches, export_csv_bytes
)
from sample_data import make_sample_data

st.set_page_config(page_title="SOC Metrics Studio", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2.5rem; max-width: 1440px;}
.metric-note {color: #6b7280; font-size: .82rem;}
.small-caps {text-transform: uppercase; letter-spacing: .08em; font-size: .72rem; color: #64748b;}
.hero {padding: 1.2rem 1.4rem; border: 1px solid rgba(128,128,128,.25); border-radius: 14px; margin-bottom: 1rem;}
</style>
""", unsafe_allow_html=True)

st.title("🛡️ SOC Metrics Studio")
st.caption("A local-first workspace for transparent, operational SOC reporting.")

with st.sidebar:
    st.header("Workspace")
    page = st.radio("Go to", ["Dashboard", "Case study", "Data dictionary"], label_visibility="collapsed")
    st.divider()
    st.subheader("Data")
    st.caption("Upload your own CSVs or use the included synthetic dataset.")
    alerts_file = st.file_uploader("Alerts CSV", type="csv", key="alerts")
    patches_file = st.file_uploader("Patch records CSV", type="csv", key="patches")
    use_sample = st.toggle("Use synthetic sample data", value=(alerts_file is None and patches_file is None))
    st.caption("Files are processed in this running app session. No upload endpoint or database is configured.")

sample_alerts, sample_patches = make_sample_data()
alerts = pd.read_csv(alerts_file) if alerts_file else sample_alerts if use_sample else pd.DataFrame()
patches = pd.read_csv(patches_file) if patches_file else sample_patches if use_sample else pd.DataFrame()

alert_errors = validate_alerts(alerts) if not alerts.empty else ["No alert records loaded."]
patch_errors = validate_patches(patches) if not patches.empty else ["No patch records loaded."]

if page == "Dashboard":
    st.markdown('<div class="hero"><div class="small-caps">Security operations · measurement workspace</div><h2 style="margin:.3rem 0">Operational signals, not a security score</h2><div>Track workload, response timing, classification quality, phishing reporting and patch timeliness. Interpret these alongside incident context, control coverage and risk.</div></div>', unsafe_allow_html=True)

    if alert_errors or patch_errors:
        with st.expander("Data validation", expanded=True):
            if alert_errors:
                st.error("Alerts: " + " | ".join(alert_errors))
            if patch_errors:
                st.error("Patches: " + " | ".join(patch_errors))
    if alerts.empty:
        st.warning("Load an alerts CSV or enable synthetic sample data to view alert metrics.")
    elif alert_errors:
        st.error("The alert CSV is missing required columns. Correct the schema using the Data dictionary page.")
    elif not patches.empty and patch_errors:
        st.error("The patch CSV is missing required columns. Correct the schema using the Data dictionary page.")
    else:
        alerts["created_at"] = pd.to_datetime(alerts["created_at"], errors="coerce", utc=True)
        if "acknowledged_at" in alerts:
            alerts["acknowledged_at"] = pd.to_datetime(alerts["acknowledged_at"], errors="coerce", utc=True)
        if "contained_at" in alerts:
            alerts["contained_at"] = pd.to_datetime(alerts["contained_at"], errors="coerce", utc=True)
        teams = sorted(alerts["team"].dropna().astype(str).unique()) if "team" in alerts else []
        severities = sorted(alerts["severity"].dropna().astype(str).unique()) if "severity" in alerts else []
        c1, c2, c3 = st.columns(3)
        selected_teams = c1.multiselect("Team", teams, default=teams)
        selected_severities = c2.multiselect("Severity", severities, default=severities)
        date_min = alerts["created_at"].min().date() if alerts["created_at"].notna().any() else None
        date_max = alerts["created_at"].max().date() if alerts["created_at"].notna().any() else None
        date_range = c3.date_input("Created date range", value=(date_min, date_max)) if date_min else None
        filtered_alerts = filter_alerts(alerts, selected_teams, selected_severities, date_range)
        filtered_patches = filter_patches(patches, selected_teams, selected_severities) if not patches.empty else patches
        metrics = calculate_metrics(filtered_alerts, filtered_patches)

        st.subheader("At a glance")
        cards = [
            ("Alert volume", f'{metrics["alert_volume"]:,}', "Alerts in selected period"),
            ("Mean time to acknowledge", metrics["mtta_display"], "Mean created → acknowledged"),
            ("Mean time to contain", metrics["mttc_display"], "Mean created → contained"),
            ("False-positive rate", metrics["fpr_display"], "False positives / resolved alerts"),
            ("Phishing reports", f'{metrics["phishing_reports"]:,}', "Records categorized as phishing report"),
            ("Patch SLA compliance", metrics["patch_sla_display"], "Patched by due date / patches due"),
        ]
        cols = st.columns(3)
        for i, (label, value, note) in enumerate(cards):
            with cols[i % 3]:
                st.metric(label, value)
                st.markdown(f'<div class="metric-note">{note}</div>', unsafe_allow_html=True)

        st.divider()
        st.subheader("Weekly trends")
        trend = weekly_trends(filtered_alerts, filtered_patches)
        if not trend.empty:
            t1, t2 = st.columns(2)
            with t1:
                st.plotly_chart(px.bar(trend, x="week", y="alert_volume", title="Alert volume by week",
                                       labels={"week":"Week starting","alert_volume":"Alerts"}), use_container_width=True)
                st.plotly_chart(px.line(trend, x="week", y="mtta_minutes", markers=True,
                                        title="Mean time to acknowledge",
                                        labels={"week":"Week starting","mtta_minutes":"Minutes"}), use_container_width=True)
            with t2:
                st.plotly_chart(px.line(trend, x="week", y="mttc_minutes", markers=True,
                                        title="Mean time to contain",
                                        labels={"week":"Week starting","mttc_minutes":"Minutes"}), use_container_width=True)
                st.plotly_chart(px.line(trend, x="week", y="false_positive_rate", markers=True,
                                        title="False-positive rate",
                                        labels={"week":"Week starting","false_positive_rate":"Rate"}), use_container_width=True)
                if "phishing_reports" in trend:
                    st.plotly_chart(px.bar(trend, x="week", y="phishing_reports",
                                           title="Phishing reports by week",
                                           labels={"week":"Week starting","phishing_reports":"Reports"}), use_container_width=True)
                if "patch_sla_compliance" in trend:
                    st.plotly_chart(px.line(trend, x="week", y="patch_sla_compliance", markers=True,
                                            title="Patch SLA compliance by due week",
                                            labels={"week":"Week starting","patch_sla_compliance":"Compliance rate"}), use_container_width=True)
            st.dataframe(trend, use_container_width=True, hide_index=True)
        else:
            st.info("No valid dated alert rows are available for weekly trends.")

        st.subheader("Export filtered data")
        e1, e2 = st.columns(2)
        with e1:
            st.download_button("Download filtered alerts CSV",
                data=export_csv_bytes(filtered_alerts), file_name="soc_filtered_alerts.csv", mime="text/csv")
        with e2:
            st.download_button("Download filtered patches CSV",
                data=export_csv_bytes(filtered_patches), file_name="soc_filtered_patches.csv", mime="text/csv")

        with st.expander("Metric definitions and interpretation"):
            st.markdown("""
- **Alert volume:** number of alert rows after filters. It is workload, not incident count.
- **MTTA:** arithmetic mean of `acknowledged_at - created_at`, in minutes, for rows with both timestamps.
- **MTTC:** arithmetic mean of `contained_at - created_at`, in minutes, for rows with both timestamps. This is time from alert creation, not necessarily incident start.
- **False-positive rate:** `disposition == false_positive` divided by alerts with `status == resolved`. Unresolved rows are excluded.
- **Phishing reports:** count of rows where `category == phishing_report`. This counts reports represented in the alert file, not user reporting propensity.
- **Patch SLA compliance:** patches with a non-null `patched_at` on or before `due_at`, divided by patches with a due date. Unpatched overdue items count as non-compliant.

Means exclude missing or negative durations. Averages can hide long-tail delays; inspect distributions and percentiles before making staffing or performance decisions.
            """)

elif page == "Case study":
    st.title("Portfolio case study")
    st.caption("SOC Metrics Studio · Local-first CSV analytics")
    st.markdown("""
### Problem
SOC teams often report isolated KPIs without consistent definitions, denominators or caveats. This creates misleading comparisons between teams, time periods and severity groups.

### Solution
A lightweight Python + Streamlit dashboard that ingests two CSV datasets (alerts and patch records), validates required fields, applies team/severity/date filters, calculates six operational measures and plots weekly trends. Users can export the filtered records for follow-up analysis.

### Example insights from the synthetic dataset
- Alert volume varies by week and team; volume alone cannot distinguish improved detection from increased noise.
- A falling mean response time may conceal a small number of very delayed high-severity alerts.
- False-positive rate depends on analyst classification quality and on which alerts are marked resolved.
- Patch SLA compliance should be segmented by severity, asset criticality, exposure and approved exception status—not treated as a universal pass/fail signal.

### Design choices
- Explicit formulas and denominator rules are visible in the dashboard.
- Missing timestamps are excluded from timing means rather than silently treated as zero.
- Unpatched items with a due date remain in the SLA denominator and are non-compliant.
- Synthetic records are deterministic and clearly labelled as demonstration data.
- CSV import/export keeps the project portable and avoids requiring a hosted service.

### Limitations and responsible interpretation
Metrics are operational indicators, not proof of security effectiveness. They do not directly measure attacker dwell time, business impact, control coverage, detection gaps, asset criticality, user reporting culture or adversary adaptation. Mean values are sensitive to outliers. Team comparisons can be unfair when alert mix, staffing, tooling, business hours or case complexity differ. Patch records do not model risk-based deferrals or compensating controls.

Use these measures with incident reviews, threat-informed coverage assessments, control validation, vulnerability exposure, business impact and qualitative analyst feedback. Do not use them as standalone employee scorecards.

### Tech stack
Python · Pandas · Streamlit · Plotly · Pytest · CSV

### Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
""")
    st.info("All included records are synthetic. Replace them with appropriately authorized, minimized operational exports before using this for real reporting.")

elif page == "Data dictionary":
    st.title("Data dictionary")
    st.caption("CSV schema contract. Column names are case-sensitive.")
    st.subheader("alerts.csv")
    st.dataframe(pd.DataFrame([
        ["alert_id","string","Unique alert identifier","Required"],
        ["created_at","ISO-8601 datetime","Alert creation/detection timestamp","Required"],
        ["acknowledged_at","ISO-8601 datetime or blank","First analyst acknowledgement","Optional"],
        ["contained_at","ISO-8601 datetime or blank","Containment timestamp","Optional"],
        ["team","string","Owning SOC team","Required"],
        ["severity","string","Alert severity, e.g. Critical/High/Medium/Low","Required"],
        ["status","string","Workflow state; resolved used in FPR denominator","Required"],
        ["disposition","string","Classification; false_positive used in FPR numerator","Required"],
        ["category","string","Alert category; phishing_report counted as report","Required"],
    ], columns=["Column","Type","Meaning","Requirement"]), use_container_width=True, hide_index=True)
    st.subheader("patches.csv")
    st.dataframe(pd.DataFrame([
        ["patch_id","string","Unique patch/remediation record ID","Required"],
        ["team","string","Owning remediation team; used for team filter","Required"],
        ["asset","string","Asset identifier or pseudonym","Required"],
        ["severity","string","Patch/vulnerability severity","Required"],
        ["due_at","ISO-8601 datetime","SLA due timestamp","Required"],
        ["patched_at","ISO-8601 datetime or blank","Completion timestamp; blank = not patched","Optional"],
        ["status","string","Patch workflow state","Required"],
    ], columns=["Column","Type","Meaning","Requirement"]), use_container_width=True, hide_index=True)
    st.markdown("### Calculation rules")
    st.code("""MTTA = mean((acknowledged_at - created_at) in minutes)
MTTC = mean((contained_at - created_at) in minutes)
False-positive rate = false_positive resolved alerts / all resolved alerts
Patch SLA compliance = patched_at <= due_at / all records with due_at
Phishing reports = count(category == 'phishing_report')
Alert volume = count(alert rows)""")
    st.caption("Rows with missing or negative elapsed times are excluded from MTTA/MTTC. FPR excludes unresolved alerts. Patch records without due_at are excluded from the SLA denominator.")
