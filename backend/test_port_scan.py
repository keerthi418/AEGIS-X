
from datetime import datetime, timezone, timedelta

from app.services.port_scan_detection import detect_port_scanning


now = datetime.now(timezone.utc)

# Simulate one remote IP contacting five different local ports.
test_observations = []

ports = [21, 22, 23, 80, 443]

for index, port in enumerate(ports):
    test_observations.append({
        "remote_ip": "203.0.113.10",
        "local_port": port,
        "timestamp": (
            now + timedelta(seconds=index * 5)
        ).isoformat()
    })

result = detect_port_scanning(
    test_observations,
    port_threshold=5,
    time_window_seconds=60
)

print("\n========== AEGIS-X PORT SCAN TEST ==========")
print(result)
print("============================================")

if result["total_alerts"] >= 1:
    print("\nSUCCESS: Possible port scanning detected.")
else:
    print("\nFAILED: Port scanning was not detected.")
