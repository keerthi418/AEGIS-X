
SEVERITY_PRIORITY = {
    "CRITICAL": 1,
    "HIGH": 2,
    "MEDIUM": 3,
    "LOW": 4
}


def filter_and_prioritize_alerts(
    alerts,
    severity=None,
    alert_type=None,
    search=None
):
    """
    Filter and prioritise security alerts.

    Filters:
    - Severity
    - Alert type
    - Username
    - Source IP
    - Description
    """

    filtered_alerts = list(alerts)

    # Filter by severity
    if severity:
        severity = severity.strip().upper()

        if severity not in SEVERITY_PRIORITY:
            raise ValueError("Invalid severity filter.")

        filtered_alerts = [
            alert for alert in filtered_alerts
            if alert.get("severity", "").upper() == severity
        ]

    # Filter by alert type
    if alert_type:
        alert_type = alert_type.strip().upper()

        filtered_alerts = [
            alert for alert in filtered_alerts
            if alert.get("alert_type", "").upper() == alert_type
        ]

    # Search username, IP address, or description
    if search:
        search = search.strip().lower()

        filtered_alerts = [
            alert for alert in filtered_alerts
            if search in str(alert.get("username", "")).lower()
            or search in str(alert.get("source_ip", "")).lower()
            or search in str(alert.get("description", "")).lower()
        ]

    # Prioritise alerts by severity
    filtered_alerts.sort(
        key=lambda alert: SEVERITY_PRIORITY.get(
            alert.get("severity", "").upper(),
            5
        )
    )

    return {
        "total_alerts": len(filtered_alerts),
        "alerts": filtered_alerts
    }
