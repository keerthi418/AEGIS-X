
from collections import defaultdict
from datetime import timedelta


def detect_brute_force(events):
    """
    Detect 3 or more failed login attempts against
    the same username from the same IP within 5 minutes.
    """

    failed_logins = defaultdict(list)
    alerts = []

    for event in events:
        event_type = str(event.get("event_type", "")).strip().lower()
        status = str(event.get("status", "")).strip().lower()

        if event_type == "login_failed" or (
            event_type == "login" and status == "failed"
        ):
            username = str(event.get("username", "unknown")).strip()
            source_ip = str(event.get("source_ip", "unknown")).strip()
            timestamp = event.get("timestamp")

            if timestamp is None or source_ip == "unknown":
                continue

            failed_logins[(username, source_ip)].append(timestamp)

    for (username, source_ip), timestamps in failed_logins.items():
        timestamps.sort()

        for index, start_time in enumerate(timestamps):
            window_end = start_time + timedelta(minutes=5)

            matching_attempts = [
                timestamp
                for timestamp in timestamps[index:]
                if timestamp <= window_end
            ]

            if len(matching_attempts) >= 3:
                alerts.append({
                    "alert_type": "BRUTE_FORCE",
                    "severity": "HIGH",
                    "username": username,
                    "source_ip": source_ip,
                    "failed_attempts": len(matching_attempts),
                    "description": (
                        f"Possible brute-force activity detected: "
                        f"{len(matching_attempts)} failed login attempts "
                        f"for user '{username}' from {source_ip} "
                        f"within 5 minutes."
                    )
                })
                break

    return alerts


def detect_password_spraying(events):
    """
    Detect failed login attempts against 3 or more
    different usernames from the same IP within 5 minutes.
    """

    failed_logins = defaultdict(list)
    alerts = []

    for event in events:
        event_type = str(event.get("event_type", "")).strip().lower()
        status = str(event.get("status", "")).strip().lower()

        if event_type == "login_failed" or (
            event_type == "login" and status == "failed"
        ):
            username = str(event.get("username", "unknown")).strip()
            source_ip = str(event.get("source_ip", "unknown")).strip()
            timestamp = event.get("timestamp")

            if (
                timestamp is None
                or source_ip == "unknown"
                or username == "unknown"
            ):
                continue

            failed_logins[source_ip].append({
                "username": username,
                "timestamp": timestamp
            })

    for source_ip, attempts in failed_logins.items():
        attempts.sort(key=lambda item: item["timestamp"])

        for index, start_attempt in enumerate(attempts):
            window_end = (
                start_attempt["timestamp"] + timedelta(minutes=5)
            )

            matching_attempts = [
                attempt
                for attempt in attempts[index:]
                if attempt["timestamp"] <= window_end
            ]

            unique_users = sorted({
                attempt["username"]
                for attempt in matching_attempts
            })

            if len(unique_users) >= 3:
                alerts.append({
                    "alert_type": "PASSWORD_SPRAYING",
                    "severity": "HIGH",
                    "source_ip": source_ip,
                    "targeted_accounts": unique_users,
                    "unique_account_count": len(unique_users),
                    "description": (
                        f"Possible password spraying detected from "
                        f"{source_ip}, targeting {len(unique_users)} "
                        f"different accounts within 5 minutes."
                    )
                })
                break

    return alerts

def detect_privilege_changes(events):
    """
    Detect account privilege and role changes
    for security analyst review.
    """

    alerts = []

    privilege_events = {
        "privilege_change",
        "role_change",
        "permission_change"
    }

    for event in events:
        event_type = str(
            event.get("event_type", "")
        ).strip().lower()

        if event_type not in privilege_events:
            continue

        username = str(
            event.get("username", "unknown")
        ).strip()

        source_ip = str(
            event.get("source_ip", "unknown")
        ).strip()

        details = str(
            event.get("details", "No additional details")
        ).strip()

        alerts.append({
            "alert_type": "PRIVILEGE_CHANGE",
            "severity": "MEDIUM",
            "username": username,
            "source_ip": source_ip,
            "event_type": event_type,
            "description": (
                f"Privilege or role modification detected "
                f"for account '{username}'. "
                f"Review required: {details}"
            ),
            "requires_review": True
        })

    return alerts
