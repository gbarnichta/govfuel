import { useEffect, useState } from "react";
import { apiRequest } from "../api";

export default function DashboardPage({ currentUser }) {
  const [health, setHealth] = useState("checking...");

  useEffect(() => {
    apiRequest("/health")
      .then((d) => setHealth(d.status))
      .catch(() => setHealth("unavailable"));
  }, []);

  return (
    <div>
      <h2>Dashboard</h2>
      <div className="card">
        <p>
          API health: <strong>{health}</strong>
        </p>
        <p>
          Signed in as <strong>{currentUser.email}</strong> ({currentUser.is_admin ? "Admin" : "User"})
        </p>
        <p>Use the sidebar to manage vehicles, stations, transactions, and audit logs.</p>
      </div>
    </div>
  );
}
