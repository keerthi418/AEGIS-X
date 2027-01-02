
import { useEffect, useState } from "react";
import {
  Monitor,
  RefreshCw,
  Search,
  Server,
  Wifi,
  WifiOff,
  AlertCircle
} from "lucide-react";
import api from "../api";

function DeviceInventory() {
  const [devices, setDevices] = useState([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchDevices = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get("/api/devices/");
      setDevices(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load device inventory."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDevices();
  }, []);

  const filteredDevices = devices.filter((device) => {
    const keyword = search.toLowerCase();

    return (
      (device.hostname || "").toLowerCase().includes(keyword) ||
      (device.ip_address || "").toLowerCase().includes(keyword) ||
      (device.operating_system || "").toLowerCase().includes(keyword)
    );
  });

  const onlineCount = devices.filter(
    (device) => device.status === "online"
  ).length;

  const offlineCount = devices.filter(
    (device) => device.status === "offline"
  ).length;

  return (
    <section className="device-page">

      <div className="device-heading">
        <div>
          <h2>Device Inventory</h2>
          <p>View and monitor registered security endpoints.</p>
        </div>

        <button
          className="view-button"
          type="button"
          onClick={fetchDevices}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      <div className="device-stats">

        <div className="device-stat-card">
          <Monitor size={22} />
          <div>
            <span>Total Devices</span>
            <h2>{devices.length}</h2>
          </div>
        </div>

        <div className="device-stat-card">
          <Wifi size={22} />
          <div>
            <span>Online Devices</span>
            <h2>{onlineCount}</h2>
          </div>
        </div>

        <div className="device-stat-card">
          <WifiOff size={22} />
          <div>
            <span>Offline Devices</span>
            <h2>{offlineCount}</h2>
          </div>
        </div>

      </div>

      <div className="panel device-table-panel">

        <div className="device-table-header">
          <div>
            <h3>Registered Endpoints</h3>
            <p>Device information retrieved from FastAPI.</p>
          </div>

          <div className="device-search">
            <Search size={17} />
            <input
              type="text"
              placeholder="Search devices..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
        </div>

        {loading ? (

          <div className="device-message">
            <RefreshCw size={22} />
            <p>Loading device inventory...</p>
          </div>

        ) : error ? (

          <div className="device-message device-error">
            <AlertCircle size={22} />
            <p>{error}</p>
            <button
              className="view-button"
              type="button"
              onClick={fetchDevices}
            >
              Try Again
            </button>
          </div>

        ) : filteredDevices.length === 0 ? (

          <div className="device-message">
            <Server size={30} />
            <h3>
              {devices.length === 0
                ? "No Devices Registered"
                : "No Matching Devices"}
            </h3>
            <p>
              {devices.length === 0
                ? "Register an authorised endpoint to see it here."
                : "Try a different search keyword."}
            </p>
          </div>

        ) : (

          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>DEVICE</th>
                  <th>IP ADDRESS</th>
                  <th>OPERATING SYSTEM</th>
                  <th>TYPE</th>
                  <th>STATUS</th>
                  <th>AGENT</th>
                </tr>
              </thead>

              <tbody>
                {filteredDevices.map((device) => (
                  <tr key={device.id}>
                    <td>
                      <strong>{device.hostname || "Unknown"}</strong>
                      <small>Device ID: {device.id}</small>
                    </td>

                    <td>{device.ip_address || "N/A"}</td>

                    <td>{device.operating_system || "N/A"}</td>

                    <td>{device.device_type || "N/A"}</td>

                    <td>
                      <span
                        className={`severity ${
                          device.status === "online"
                            ? "low"
                            : device.status === "offline"
                            ? "high"
                            : "medium"
                        }`}
                      >
                        {device.status || "unknown"}
                      </span>
                    </td>

                    <td>
                      {device.agent_installed ? "Installed" : "Not Installed"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

        )}

      </div>

    </section>
  );
}

export default DeviceInventory;
