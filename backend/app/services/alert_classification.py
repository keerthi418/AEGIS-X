
def classify_alerts(alerts):
    """
    Classify security alerts by severity and
    provide investigation recommendations.
    """

    severity_counts = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    recommendations = {
        "BRUTE_FORCE": (
            "Review authentication logs, verify the account owner, "
            "and investigate the source IP."
        ),
        "PASSWORD_SPRAYING": (
            "Review failed login patterns across targeted accounts "
            "and investigate the source IP."
        ),
        "PRIVILEGE_CHANGE": (
            "Verify whether the privilege or role modification "
            "was authorised. Review the actor and change history."
        )
    }

    classified_alerts = []

    for alert in alerts:

        severity = str(
            alert.get("severity", "LOW")
        ).upper()

        if severity not in severity_counts:
            severity = "LOW"

        alert_type = str(
            alert.get("alert_type", "UNKNOWN")
        ).upper()

        classified_alert = {
            **alert,
            "severity": severity,
            "recommendation": recommendations.get(
                alert_type,
                "Review the event and investigate supporting evidence."
            )
        }

        severity_counts[severity] += 1

        classified_alerts.append(classified_alert)

    summary = {
        "total_alerts": len(classified_alerts),
        "severity_counts": severity_counts
    }

    return {
        "summary": summary,
        "alerts": classified_alerts
    }
