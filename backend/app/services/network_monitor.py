
import socket
import psutil


def get_network_connections():
    connections = []

    try:
        active_connections = psutil.net_connections(kind="inet")

        for connection in active_connections:

            local_ip = None
            local_port = None
            remote_ip = None
            remote_port = None

            if connection.laddr:
                local_ip = connection.laddr.ip
                local_port = connection.laddr.port

            if connection.raddr:
                remote_ip = connection.raddr.ip
                remote_port = connection.raddr.port

            protocol = (
                "TCP"
                if connection.type == socket.SOCK_STREAM
                else "UDP"
                if connection.type == socket.SOCK_DGRAM
                else "UNKNOWN"
            )

            connections.append({
                "protocol": protocol,
                "local_ip": local_ip,
                "local_port": local_port,
                "remote_ip": remote_ip,
                "remote_port": remote_port,
                "status": connection.status or "UNKNOWN",
                "pid": connection.pid
            })

        return {
            "status": "success",
            "total_connections": len(connections),
            "connections": connections
        }

    except psutil.AccessDenied:
        raise PermissionError(
            "Permission denied while accessing network connections."
        )

    except Exception as error:
        raise RuntimeError(
            f"Network monitoring failed: {str(error)}"
        )
