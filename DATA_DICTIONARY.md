# Data dictionary

## alerts.csv

| Column | Type | Meaning | Required |
|---|---|---|---|
| alert_id | string | Unique alert identifier | Yes |
| created_at | ISO-8601 datetime | Alert creation/detection timestamp | Yes |
| acknowledged_at | ISO-8601 datetime or blank | First analyst acknowledgement | No |
| contained_at | ISO-8601 datetime or blank | Containment timestamp | No |
| team | string | Owning SOC team | Yes |
| severity | string | Critical/High/Medium/Low or local taxonomy | Yes |
| status | string | Workflow state; `resolved` defines FPR denominator | Yes |
| disposition | string | Classification; `false_positive` defines numerator | Yes |
| category | string | `phishing_report` rows count as phishing reports | Yes |

## patches.csv

| Column | Type | Meaning | Required |
|---|---|---|---|
| patch_id | string | Unique patch/remediation record | Yes |
| team | string | Owning remediation team | Yes |
| asset | string | Asset identifier or pseudonym | Yes |
| severity | string | Patch/vulnerability severity | Yes |
| due_at | ISO-8601 datetime | SLA due timestamp | Yes |
| patched_at | ISO-8601 datetime or blank | Completion timestamp | No |
| status | string | Workflow state | Yes |

## Formulae

- Alert volume = number of alert rows after filters.
- MTTA = arithmetic mean of `acknowledged_at - created_at`, in minutes.
- MTTC = arithmetic mean of `contained_at - created_at`, in minutes.
- False-positive rate = resolved alerts classified `false_positive` / all resolved alerts.
- Phishing reports = count of records with `category == phishing_report`.
- Patch SLA compliance = records with `patched_at <= due_at` / all records with a non-null `due_at`.

Missing or negative elapsed times are excluded from MTTA/MTTC. Unresolved alerts are excluded from the false-positive rate denominator. Patches with a due date but no completion timestamp count as not compliant. Patch records with no due date are excluded from the SLA denominator. All timestamp inputs are parsed as UTC.

Averages can hide outliers. These measures do not establish security effectiveness or business risk reduction by themselves.
