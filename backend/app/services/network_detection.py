
COMMON_REMOTE_PORTS = {
    20, 21, 22, 25, 53, 80, 110, 123,
    143, 443, 465, 587, 993, 995, 3306,
    3389, 5432, 8080, 8443
}


def detect_unusual_remote_ports(
    connections,
    allowed_ports=None
):
    if allowed_ports is None:
        allowed_ports = COMMON_REMOTE_PORTS

    alerts = []
    ignored_local_connections = 0

    for connection in connections:
        remote_ip = connection.get("remote_ip")
        remote_port = connection.get("remote_port")
        local_ip = connection.get("local_ip")
        status = connection.get("status", "").upper()

        if not remote_ip or remote_port is None:
            continue

        if status != "ESTABLISHED":
            continue

        # Ignore loopback connections.
        if remote_ip in {"127.0.0.1", "::1"}:
            ignored_local_connections += 1
            continue

        if remote_port not in allowed_ports:
            alerts.append({
                "alert_type": "UNUSUAL_REMOTE_PORT",
                "severity": "LOW",
                "remote_ip": remote_ip,
                "remote_port": remote_port,
                "local_ip": local_ip,
                "local_port": connection.get("local_port"),
                "protocol": connection.get("protocol"),
                "pid": connection.get("pid"),
                "description": (
                    f"Established external connection detected "
                    f"on unusual remote port {remote_port}."
                ),
                "requires_review": True
            })

    return {
        "status": "success",
        "detection_type": "UNUSUAL_REMOTE_PORT",
        "total_alerts": len(alerts),
        "ignored_local_connections": ignored_local_connections,
        "alerts": alerts
    }
