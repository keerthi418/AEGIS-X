
from collections import defaultdict
from datetime import datetime, timezone, timedelta


def detect_port_scanning(
    observations,
    port_threshold=5,
    time_window_seconds=60
):
    grouped_connections = defaultdict(list)

    for item in observations:
        remote_ip = item.get("remote_ip")
        local_port = item.get("local_port")
        timestamp = item.get("timestamp")

        if not remote_ip or local_port is None or not timestamp:
            continue

        try:
            event_time = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            )

            if event_time.tzinfo is None:
                event_time = event_time.replace(
                    tzinfo=timezone.utc
                )

            event_time = event_time.astimezone(timezone.utc)

        except (ValueError, TypeError):
            continue

        grouped_connections[remote_ip].append({
            "local_port": int(local_port),
            "timestamp": event_time
        })

    alerts = []

    for remote_ip, events in grouped_connections.items():
        events.sort(key=lambda item: item["timestamp"])

        left = 0

        for right in range(len(events)):
            while (
                events[right]["timestamp"]
                - events[left]["timestamp"]
            ).total_seconds() > time_window_seconds:
                left += 1

            window_events = events[left:right + 1]

            unique_ports = sorted({
                event["local_port"]
                for event in window_events
            })

            if len(unique_ports) >= port_threshold:
                alerts.append({
                    "alert_type": "POSSIBLE_PORT_SCANNING",
                    "severity": "MEDIUM",
                    "remote_ip": remote_ip,
                    "targeted_ports": unique_ports,
                    "unique_port_count": len(unique_ports),
                    "time_window_seconds": time_window_seconds,
                    "description": (
                        f"Remote IP {remote_ip} was observed "
                        f"connecting to {len(unique_ports)} "
                        f"different local ports within "
                        f"{time_window_seconds} seconds."
                    ),
                    "requires_review": True
                })
                break

    return {
        "status": "success",
        "detection_type": "POSSIBLE_PORT_SCANNING",
        "total_alerts": len(alerts),
        "alerts": alerts
    }
