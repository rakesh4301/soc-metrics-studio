import pandas as pd
from metrics import calculate_metrics, weekly_trends, filter_alerts, validate_alerts
from sample_data import make_sample_data

def test_metrics_calculation_and_denominators():
    alerts = pd.DataFrame([
        ["1","2026-01-01T00:00:00Z","2026-01-01T00:10:00Z","2026-01-01T01:00:00Z","A","High","resolved","false_positive","endpoint"],
        ["2","2026-01-01T00:00:00Z","2026-01-01T00:20:00Z","","A","Low","open","unknown","phishing_report"],
        ["3","2026-01-01T00:00:00Z","","2026-01-01T02:00:00Z","B","High","resolved","true_positive","malware"],
    ], columns=["alert_id","created_at","acknowledged_at","contained_at","team","severity","status","disposition","category"])
    patches = pd.DataFrame([
        ["p1","A","x","High","2026-01-02T00:00:00Z","2026-01-01T00:00:00Z","patched"],
        ["p2","A","y","High","2026-01-02T00:00:00Z","","overdue"],
        ["p3","B","z","Low","","","unknown"],
    ], columns=["patch_id","team","asset","severity","due_at","patched_at","status"])
    result = calculate_metrics(alerts, patches)
    assert result["alert_volume"] == 3
    assert result["mtta_minutes"] == 15
    assert result["mttc_minutes"] == 90
    assert result["fpr"] == 0.5
    assert result["phishing_reports"] == 1
    assert result["patch_sla"] == 0.5

def test_negative_duration_is_excluded():
    alerts = pd.DataFrame([
        ["1","2026-01-02T00:00:00Z","2026-01-01T23:00:00Z","","A","High","resolved","true_positive","endpoint"]
    ], columns=["alert_id","created_at","acknowledged_at","contained_at","team","severity","status","disposition","category"])
    result = calculate_metrics(alerts, pd.DataFrame())
    assert result["mtta_minutes"] is None
    assert result["mtta_display"] == "N/A"

def test_weekly_trend_and_filters():
    alerts, patches = make_sample_data()
    trend = weekly_trends(alerts, patches)
    assert not trend.empty
    assert trend["alert_volume"].sum() == len(alerts)
    assert "phishing_reports" in trend.columns
    assert "patch_sla_compliance" in trend.columns
    filtered_p = __import__("metrics").filter_patches(patches, ["Blue"], ["High"])
    assert set(filtered_p["severity"]) <= {"High"}
    filtered = filter_alerts(alerts, ["Blue"], ["High"])
    assert set(filtered["team"]) <= {"Blue"}
    assert set(filtered["severity"]) <= {"High"}

def test_schema_validation():
    assert validate_alerts(pd.DataFrame({"alert_id": []}))
