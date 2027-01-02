
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database.models import Alert


def investigate_alert(db: Session, alert_id: int):

    # Find primary alert
    primary_alert = (
        db.query(Alert)
        .filter(Alert.id == alert_id)
        .first()
    )

    if not primary_alert:
        raise ValueError("Alert not found.")

    # Find related alerts
    conditions = []

    if primary_alert.username:
        conditions.append(Alert.username == primary_alert.username)

    if primary_alert.source_ip:
        conditions.append(Alert.source_ip == primary_alert.source_ip)

    related_alerts = []

    if conditions:
        related_alerts = (
            db.query(Alert)
            .filter(
                Alert.id != alert_id,
                or_(*conditions)
            )
            .order_by(Alert.created_at.desc())
            .limit(20)
            .all()
        )

    # Build evidence
    all_alerts = [primary_alert] + related_alerts

    evidence = []

    for alert in all_alerts:
        evidence.append({
            "alert_id": alert.id,
            "alert_type": alert.alert_type,
            "severity": alert.severity,
            "username": alert.username,
            "source_ip": alert.source_ip,
            "description": alert.description,
            "status": alert.status
        })

    # Generate assessment
    assessments = {
        "BRUTE_FORCE": (
            "Repeated failed authentication attempts detected. "
            "Possible brute-force activity requires investigation."
        ),
        "PASSWORD_SPRAYING": (
            "Authentication failures across multiple accounts "
            "suggest possible password-spraying activity."
        ),
        "PRIVILEGE_CHANGE": (
            "A privilege modification was recorded. "
            "Verify whether the change was authorised."
        ),
        "FILE_INTEGRITY_MISMATCH": (
            "The file content differs from its stored baseline. "
            "Investigate the modification and its source."
        ),
        "POSSIBLE_PORT_SCANNING": (
            "Connection observations suggest possible port-scanning "
            "activity. Verify the source and affected ports."
        )
    }

    assessment = assessments.get(
        primary_alert.alert_type,
        "The alert requires manual investigation using available evidence."
    )

    # Investigation risk assessment
    severity_counts = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    for alert in all_alerts:
        severity = str(alert.severity).upper()

        if severity in severity_counts:
            severity_counts[severity] += 1

    if severity_counts["CRITICAL"] > 0:
        risk_level = "CRITICAL"
    elif severity_counts["HIGH"] > 0:
        risk_level = "HIGH"
    elif severity_counts["MEDIUM"] > 0:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    # Identify missing evidence
    evidence_gaps = []

    if not primary_alert.username:
        evidence_gaps.append("Username information is unavailable.")

    if not primary_alert.source_ip:
        evidence_gaps.append("Source IP information is unavailable.")

    if not related_alerts:
        evidence_gaps.append(
            "No related alerts were found for correlation."
        )

    if not primary_alert.description:
        evidence_gaps.append("Alert description is unavailable.")

    if not evidence_gaps:
        evidence_gaps.append(
            "No basic evidence gaps detected. "
            "Original logs and endpoint context still require verification."
        )

    # Recommendations
    recommendations = [
        "Verify the alert against the original security logs.",
        "Identify the affected user and endpoint.",
        "Review related security events.",
        "Check whether the activity was authorised.",
        "Document investigation findings."
    ]

    return {
        "status": "success",
        "investigation": {
            "alert_id": primary_alert.id,
            "alert_type": primary_alert.alert_type,
            "severity": primary_alert.severity,
            "risk_assessment": {
                "risk_level": risk_level,
                "severity_distribution": severity_counts,
                "total_correlated_alerts": len(all_alerts)
            },
            "assessment": assessment,
            "related_alerts": len(related_alerts),
            "evidence_count": len(evidence),
            "evidence": evidence,
            "evidence_gaps": evidence_gaps,
            "recommendations": recommendations,
            "requires_analyst_review": True
        }
    }
