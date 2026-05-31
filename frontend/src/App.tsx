import { useState } from "react";
import SoftwareInventory from "./components/SoftwareInventory";

type Tab = "software" | "assets" | "vendors";

export default function App() {
  const [activeTab, setActiveTab] = useState<Tab>("software");

  return (
    <div className="app">
      <nav className="sidebar">
        <div className="sidebar-brand">
          <span className="brand-icon">VR</span>
          <span className="brand-text">Vendor Risk</span>
        </div>
        <ul className="nav-list">
          <li>
            <button
              type="button"
              className={`nav-item ${activeTab === "software" ? "active" : ""}`}
              onClick={() => setActiveTab("software")}
            >
              Software Inventory
            </button>
          </li>
          <li>
            <button
              type="button"
              className={`nav-item ${activeTab === "assets" ? "active" : ""}`}
              onClick={() => setActiveTab("assets")}
              disabled
            >
              Company Assets
            </button>
          </li>
          <li>
            <button
              type="button"
              className={`nav-item ${activeTab === "vendors" ? "active" : ""}`}
              onClick={() => setActiveTab("vendors")}
              disabled
            >
              Vendor Risk
            </button>
          </li>
        </ul>
      </nav>

      <main className="main-content">
        {activeTab === "software" && <SoftwareInventory />}
        {activeTab === "assets" && (
          <div className="placeholder-view">
            <h1>Company Assets</h1>
            <p>Asset management view coming soon.</p>
          </div>
        )}
        {activeTab === "vendors" && (
          <div className="placeholder-view">
            <h1>Vendor Risk</h1>
            <p>Vendor risk dashboard coming soon.</p>
          </div>
        )}
      </main>
    </div>
  );
}
