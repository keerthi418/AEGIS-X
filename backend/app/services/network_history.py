
from datetime import datetime, timezone


def collect_connection_history(connections):
    observations = []

    timestamp = datetime.now(timezone.utc).isoformat()

    for connection in connections:
        remote_ip = connection.get("remote_ip")
        remote_port = connection.get("remote_port")
        status = connection.get("status", "").upper()

        # Ignore connections without remote endpoints.
        if not remote_ip or remote_port is None:
            continue

        # Ignore localhost connections.
        if remote_ip in {"127.0.0.1", "::1"}:
            continue

        observations.append({
            "timestamp": timestamp,
            "remote_ip": remote_ip,
            "remote_port": remote_port,
            "local_ip": connection.get("local_ip"),
            "local_port": connection.get("local_port"),
            "protocol": connection.get("protocol"),
            "status": status,
            "pid": connection.get("pid")
        })

    return {
        "status": "success",
        "total_observations": len(observations),
        "observations": observations
    }
