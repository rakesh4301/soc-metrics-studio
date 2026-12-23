import pandas as pd

def make_sample_data():
    alerts = pd.DataFrame([
        ["A-1001","2026-11-02T08:10:00Z","2026-11-02T08:22:00Z","2026-11-02T10:10:00Z","Blue","High","resolved","true_positive","malware"],
        ["A-1002","2026-11-03T09:00:00Z","2026-11-03T09:45:00Z","2026-11-03T12:00:00Z","Blue","Medium","resolved","false_positive","endpoint"],
        ["A-1003","2026-11-04T11:30:00Z","2026-11-04T11:42:00Z","","Red","Critical","investigating","unknown","identity"],
        ["A-1004","2026-11-06T13:00:00Z","2026-11-06T13:10:00Z","2026-11-06T15:30:00Z","Red","High","resolved","true_positive","phishing_report"],
        ["A-1005","2026-11-09T07:20:00Z","2026-11-09T07:35:00Z","2026-11-09T08:20:00Z","Blue","Low","resolved","false_positive","endpoint"],
        ["A-1006","2026-11-10T16:10:00Z","","","Red","Critical","open","unknown","identity"],
        ["A-1007","2026-11-11T10:00:00Z","2026-11-11T10:05:00Z","2026-11-11T10:50:00Z","Blue","High","resolved","true_positive","phishing_report"],
        ["A-1008","2026-11-13T14:40:00Z","2026-11-13T15:20:00Z","2026-11-13T18:00:00Z","Red","Medium","resolved","false_positive","email"],
        ["A-1009","2026-11-16T06:30:00Z","2026-11-16T06:45:00Z","2026-11-16T07:10:00Z","Blue","High","resolved","true_positive","malware"],
        ["A-1010","2026-11-17T12:00:00Z","2026-11-17T12:50:00Z","","Red","High","investigating","unknown","phishing_report"],
        ["A-1011","2026-11-19T08:00:00Z","2026-11-19T08:15:00Z","2026-11-19T09:45:00Z","Blue","Medium","resolved","false_positive","endpoint"],
        ["A-1012","2026-11-20T17:30:00Z","2026-11-20T17:40:00Z","2026-11-20T19:00:00Z","Red","Critical","resolved","true_positive","identity"],
        ["A-1013","2026-11-23T09:00:00Z","2026-11-23T09:08:00Z","2026-11-23T10:00:00Z","Blue","Medium","resolved","true_positive","phishing_report"],
        ["A-1014","2026-11-25T10:10:00Z","2026-11-25T11:00:00Z","2026-11-25T15:30:00Z","Red","Low","resolved","false_positive","email"],
        ["A-1015","2026-11-27T15:00:00Z","2026-11-27T15:12:00Z","2026-11-27T16:10:00Z","Blue","High","resolved","true_positive","malware"],
        ["A-1016","2026-11-30T08:30:00Z","2026-11-30T08:45:00Z","","Red","Critical","open","unknown","identity"],
    ], columns=["alert_id","created_at","acknowledged_at","contained_at","team","severity","status","disposition","category"])
    patches = pd.DataFrame([
        ["P-201","Blue","WS-014","High","2026-11-07T00:00:00Z","2026-11-06T16:00:00Z","patched"],
        ["P-202","Red","SRV-022","Critical","2026-11-08T00:00:00Z","2026-11-10T10:00:00Z","patched"],
        ["P-203","Blue","WS-018","Medium","2026-11-12T00:00:00Z","","overdue"],
        ["P-204","Red","SRV-031","High","2026-11-15T00:00:00Z","2026-11-14T12:00:00Z","patched"],
        ["P-205","Blue","WS-021","Low","2026-11-20T00:00:00Z","2026-11-19T09:00:00Z","patched"],
        ["P-206","Red","SRV-040","Critical","2026-11-22T00:00:00Z","","overdue"],
        ["P-207","Blue","WS-029","High","2026-11-28T00:00:00Z","2026-11-27T18:00:00Z","patched"],
        ["P-208","Red","SRV-044","Medium","2026-12-01T00:00:00Z","2026-12-02T10:00:00Z","patched"],
    ], columns=["patch_id","team","asset","severity","due_at","patched_at","status"])
    return alerts, patches
