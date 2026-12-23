from __future__ import annotations
from io import BytesIO
import pandas as pd

ALERT_REQUIRED = ["alert_id", "created_at", "team", "severity", "status", "disposition", "category"]
PATCH_REQUIRED = ["patch_id", "team", "asset", "severity", "due_at", "status"]

def validate_alerts(df: pd.DataFrame) -> list[str]:
    missing = [c for c in ALERT_REQUIRED if c not in df.columns]
    return [f"Missing required columns: {', '.join(missing)}"] if missing else []

def validate_patches(df: pd.DataFrame) -> list[str]:
    missing = [c for c in PATCH_REQUIRED if c not in df.columns]
    return [f"Missing required columns: {', '.join(missing)}"] if missing else []

def _dates(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    out = df.copy()
    for col in cols:
        if col in out:
            out[col] = pd.to_datetime(out[col], errors="coerce", utc=True)
    return out

def _durations(df: pd.DataFrame, end_col: str) -> pd.Series:
    if df.empty or end_col not in df or "created_at" not in df:
        return pd.Series(dtype=float)
    delta = (df[end_col] - df["created_at"]).dt.total_seconds() / 60
    return delta[delta.notna() & (delta >= 0)]

def _mean_or_none(values: pd.Series):
    return float(values.mean()) if not values.empty else None

def _fmt_minutes(value):
    return "N/A" if value is None else f"{value:,.1f} min"

def _fmt_pct(value):
    return "N/A" if value is None else f"{value * 100:.1f}%"

def calculate_metrics(alerts: pd.DataFrame, patches: pd.DataFrame) -> dict:
    a = _dates(alerts, ["created_at", "acknowledged_at", "contained_at"])
    p = _dates(patches, ["due_at", "patched_at"])
    mtta = _mean_or_none(_durations(a, "acknowledged_at"))
    mttc = _mean_or_none(_durations(a, "contained_at"))
    resolved = a[a["status"].astype(str).str.lower() == "resolved"] if "status" in a else a.iloc[0:0]
    fpr = None
    if not resolved.empty:
        fpr = float((resolved["disposition"].astype(str).str.lower() == "false_positive").mean())
    phishing = int((a["category"].astype(str).str.lower() == "phishing_report").sum()) if "category" in a else 0
    due = p[p["due_at"].notna()] if "due_at" in p else p.iloc[0:0]
    sla = None
    if not due.empty:
        compliant = due["patched_at"].notna() & (due["patched_at"] <= due["due_at"])
        sla = float(compliant.mean())
    return {
        "alert_volume": int(len(a)), "mtta_minutes": mtta, "mttc_minutes": mttc,
        "mtta_display": _fmt_minutes(mtta), "mttc_display": _fmt_minutes(mttc),
        "fpr": fpr, "fpr_display": _fmt_pct(fpr), "phishing_reports": phishing,
        "patch_sla": sla, "patch_sla_display": _fmt_pct(sla),
    }

def filter_alerts(df, teams=None, severities=None, date_range=None):
    out = df.copy()
    if teams is not None and "team" in out:
        out = out[out["team"].astype(str).isin([str(x) for x in teams])]
    if severities is not None and "severity" in out:
        out = out[out["severity"].astype(str).isin([str(x) for x in severities])]
    if date_range and "created_at" in out and len(date_range) == 2 and all(date_range):
        dates = pd.to_datetime(out["created_at"], errors="coerce", utc=True)
        start = pd.Timestamp(date_range[0], tz="UTC")
        end = pd.Timestamp(date_range[1], tz="UTC") + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
        out = out[dates.between(start, end)]
    return out

def filter_patches(df, teams=None, severities=None):
    out = df.copy()
    if teams is not None and "team" in out:
        out = out[out["team"].astype(str).isin([str(x) for x in teams])]
    if severities is not None and "severity" in out:
        out = out[out["severity"].astype(str).isin([str(x) for x in severities])]
    return out

def weekly_trends(alerts: pd.DataFrame, patches: pd.DataFrame | None = None) -> pd.DataFrame:
    if alerts.empty or "created_at" not in alerts:
        return pd.DataFrame()
    a = _dates(alerts, ["created_at", "acknowledged_at", "contained_at"])
    a = a[a["created_at"].notna()].copy()
    if a.empty:
        return pd.DataFrame()
    a["week"] = a["created_at"].dt.to_period("W-SUN").dt.start_time.dt.date.astype(str)
    rows = []
    for week, group in a.groupby("week"):
        resolved = group[group["status"].astype(str).str.lower() == "resolved"]
        fpr = (resolved["disposition"].astype(str).str.lower() == "false_positive").mean() if len(resolved) else None
        ack = _durations(group, "acknowledged_at")
        contained = _durations(group, "contained_at")
        rows.append({
            "week": week, "alert_volume": len(group),
            "mtta_minutes": float(ack.mean()) if len(ack) else None,
            "mttc_minutes": float(contained.mean()) if len(contained) else None,
            "false_positive_rate": float(fpr) if fpr is not None and pd.notna(fpr) else None,
            "phishing_reports": int((group["category"].astype(str).str.lower() == "phishing_report").sum()),
        })
    trend = pd.DataFrame(rows).sort_values("week").reset_index(drop=True)
    if patches is not None and not patches.empty and "due_at" in patches:
        p = _dates(patches, ["due_at", "patched_at"])
        p = p[p["due_at"].notna()].copy()
        p["week"] = p["due_at"].dt.to_period("W-SUN").dt.start_time.dt.date.astype(str)
        patch_rows = []
        for week, group in p.groupby("week"):
            compliant = group["patched_at"].notna() & (group["patched_at"] <= group["due_at"])
            patch_rows.append({"week": week, "patch_sla_compliance": float(compliant.mean())})
        if patch_rows:
            trend = trend.merge(pd.DataFrame(patch_rows), on="week", how="outer").sort_values("week")
    return trend.reset_index(drop=True)

def export_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")
