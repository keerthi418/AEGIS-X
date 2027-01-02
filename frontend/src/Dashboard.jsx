
import { useState } from "react";

import {
  LayoutDashboard,
  Monitor,
  ShieldAlert,
  Network,
  Search,
  FileSearch,
  ClipboardList,
  FileText,
  History,
  Settings,
  Bell,
  ShieldCheck,
  Activity,
  Server,
  AlertTriangle,
  ArrowUpRight,
  CircleCheck,
  Clock,
  Construction,
  LogOut
} from "lucide-react";

import DeviceInventory from "./pages/DeviceInventory";

const stats = [
  {
    title: "Total Devices",
    value: "128",
    detail: "Sample dashboard data",
    icon: Monitor
  },
  {
    title: "Active Alerts",
    value: "12",
    detail: "Sample dashboard data",
    icon: ShieldAlert
  },
  {
    title: "Critical Threats",
    value: "03",
    detail: "Sample dashboard data",
    icon: AlertTriangle
  },
  {
    title: "Network Events",
    value: "1,284",
    detail: "Sample dashboard data",
    icon: Activity
  }
];

const alerts = [
  {
    id: "ALT-001",
    type: "Brute Force Attempt",
    source: "192.168.1.105",
    severity: "HIGH",
    status: "Investigating",
    time: "10:42 AM"
  },
  {
    id: "ALT-002",
    type: "Privilege Change",
    source: "192.168.1.110",
    severity: "MEDIUM",
    status: "Open",
    time: "10:35 AM"
  },
  {
    id: "ALT-003",
    type: "File Integrity Mismatch",
    source: "DESKTOP-01",
    severity: "HIGH",
    status: "Open",
    time: "10:21 AM"
  }
];

const navigation = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "Device Inventory", icon: Monitor },
  { label: "Alert Management", icon: ShieldAlert },
  { label: "Network Monitoring", icon: Network },
  { label: "CSV Forensics", icon: FileSearch },
  { label: "AI Investigation", icon: Search },
  { label: "Incident Response", icon: ClipboardList },
  { label: "Security Reports", icon: FileText },
  { label: "Audit Logs", icon: History },
  { label: "Settings", icon: Settings }
];

function Dashboard() {
  const [activePage, setActivePage] = useState("Overview");

  const user = JSON.parse(
    sessionStorage.getItem("aegis_user") || "{}"
  );

  const handleLogout = () => {
    sessionStorage.removeItem("aegis_token");
    sessionStorage.removeItem("aegis_user");
    window.location.href = "/login";
  };

  return (
    <div className="app-layout">

      {/* SIDEBAR */}
      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">
            <ShieldCheck size={25} />
          </div>

          <div>
            <h2>AEGIS-X</h2>
            <span>SECURITY PLATFORM</span>
          </div>
        </div>

        <div className="nav-heading">MAIN MENU</div>

        <nav className="navigation">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.label}
                type="button"
                className={`nav-item ${
                  activePage === item.label ? "active" : ""
                }`}
                onClick={() => setActivePage(item.label)}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="user-profile">

            <div className="avatar">
              {(user.username || "AD")
                .slice(0, 2)
                .toUpperCase()}
            </div>

            <div>
              <strong>{user.username || "Administrator"}</strong>
              <span>{user.role || "Security Admin"}</span>
            </div>

            <div className="online-dot" />
          </div>
        </div>

      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        {/* HEADER */}
        <header className="topbar">

          <div>
            <span className="breadcrumb">
              AEGIS-X / {activePage}
            </span>

            <h1>
              {activePage === "Overview"
                ? "Security Overview"
                : activePage}
            </h1>
          </div>

          <div className="topbar-right">

            <div className="system-status">
              <span className="online-dot" />
              System Online
            </div>

            <button
              className="notification-button"
              aria-label="Notifications"
              type="button"
            >
              <Bell size={19} />
              <span />
            </button>

            <button
              type="button"
              className="view-button"
              onClick={handleLogout}
            >
              <LogOut size={16} />
              Logout
            </button>

          </div>

        </header>

        {/* OVERVIEW */}
        {activePage === "Overview" ? (

          <>

            <section className="welcome-section">

              <div>
                <h2>Welcome to AEGIS-X</h2>

                <p>
                  Monitor your infrastructure, investigate threats
                  and manage security incidents from one place.
                </p>
              </div>

              <div className="protection-badge">
                <ShieldCheck size={20} />
                Protection Monitoring
              </div>

            </section>

            {/* STATISTICS */}
            <section className="stats-grid">

              {stats.map((stat) => {
                const Icon = stat.icon;

                return (
                  <div className="stat-card" key={stat.title}>

                    <div className="stat-top">
                      <span>{stat.title}</span>

                      <div className="stat-icon">
                        <Icon size={20} />
                      </div>
                    </div>

                    <h2>{stat.value}</h2>
                    <p>{stat.detail}</p>

                  </div>
                );
              })}

            </section>

            {/* ALERTS AND HEALTH */}
            <section className="content-grid">

              <div className="panel alerts-panel">

                <div className="panel-header">

                  <div>
                    <h3>Recent Security Alerts</h3>
                    <p>Sample alert records — API integration pending</p>
                  </div>

                  <button
                    className="view-button"
                    type="button"
                    onClick={() =>
                      setActivePage("Alert Management")
                    }
                  >
                    View all
                    <ArrowUpRight size={15} />
                  </button>

                </div>

                <div className="table-wrapper">

                  <table>

                    <thead>
                      <tr>
                        <th>ALERT</th>
                        <th>SOURCE</th>
                        <th>SEVERITY</th>
                        <th>STATUS</th>
                        <th>TIME</th>
                      </tr>
                    </thead>

                    <tbody>

                      {alerts.map((alert) => (

                        <tr key={alert.id}>

                          <td>
                            <strong>{alert.type}</strong>
                            <small>{alert.id}</small>
                          </td>

                          <td>{alert.source}</td>

                          <td>
                            <span
                              className={`severity ${alert.severity.toLowerCase()}`}
                            >
                              {alert.severity}
                            </span>
                          </td>

                          <td>{alert.status}</td>
                          <td>{alert.time}</td>

                        </tr>

                      ))}

                    </tbody>

                  </table>

                </div>

              </div>

              {/* SYSTEM HEALTH */}
              <div className="panel health-panel">

                <div className="panel-header">

                  <div>
                    <h3>System Health</h3>
                    <p>Platform status overview</p>
                  </div>

                  <Activity size={19} className="health-icon" />

                </div>

                <div className="health-item">
                  <Server size={19} />

                  <div>
                    <strong>Backend API</strong>
                    <span>FastAPI service</span>
                  </div>

                  <span className="health-online">Online</span>
                </div>

                <div className="health-item">
                  <Monitor size={19} />

                  <div>
                    <strong>Device Inventory</strong>
                    <span>Endpoint management</span>
                  </div>

                  <span className="health-online">Ready</span>
                </div>

                <div className="health-item">
                  <Network size={19} />

                  <div>
                    <strong>Network Monitor</strong>
                    <span>Network observations</span>
                  </div>

                  <span className="health-online">Ready</span>
                </div>

                <div className="health-item">
                  <CircleCheck size={19} />

                  <div>
                    <strong>Audit Logging</strong>
                    <span>Activity tracking</span>
                  </div>

                  <span className="health-online">Active</span>
                </div>

              </div>

            </section>

          </>

        ) : activePage === "Device Inventory" ? (

          /* REAL DEVICE INVENTORY API INTEGRATION */
          <DeviceInventory />

        ) : (

          /* OTHER MODULE PLACEHOLDERS */
          <section
            className="panel"
            style={{
              marginTop: "25px",
              minHeight: "350px"
            }}
          >

            <div
              style={{
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "center",
                minHeight: "300px",
                textAlign: "center",
                gap: "15px"
              }}
            >

              <div className="brand-icon">
                <Construction size={28} />
              </div>

              <h2 style={{ color: "#e8eef8" }}>
                {activePage}
              </h2>

              <p style={{ color: "#91a5bd", fontSize: "13px" }}>
                This module is ready for backend integration.
              </p>

              <p style={{ color: "#647891", fontSize: "11px" }}>
                AEGIS-X API integration will be added module by module.
              </p>

              <button
                type="button"
                className="view-button"
                onClick={() => setActivePage("Overview")}
              >
                Back to Overview
                <ArrowUpRight size={15} />
              </button>

            </div>

          </section>

        )}

        {/* FOOTER */}
        <footer className="dashboard-footer">

          <span>
            AEGIS-X Security Platform · Version 1.0.0
          </span>

          <span>
            <Clock size={14} />
            Dashboard
          </span>

        </footer>

      </main>

    </div>
  );
}

export default Dashboard;
