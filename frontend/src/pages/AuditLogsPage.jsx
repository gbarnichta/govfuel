import { useEffect, useMemo, useState } from "react";
import { apiRequest } from "../api";

export default function AuditLogsPage({ currentUser }) {
  const isAdmin = currentUser?.is_admin;
  const [logs, setLogs] = useState([]);
  const [entityType, setEntityType] = useState("all");
  const [action, setAction] = useState("all");
  const [error, setError] = useState("");

  useEffect(() => {
    if (!isAdmin) return;
    apiRequest("/audit-logs")
      .then(setLogs)
      .catch((e) => setError(e.message));
  }, [isAdmin]);

  const filtered = useMemo(() => {
    return logs.filter((log) => {
      const matchEntity = entityType === "all" || log.entity_type === entityType;
      const matchAction = action === "all" || log.action === action;
      return matchEntity && matchAction;
    });
  }, [logs, entityType, action]);

  if (!isAdmin) {
    return (
      <div className="card">
        <h2>Audit Logs</h2>
        <p className="error">Admin access required.</p>
      </div>
    );
  }

  const entityOptions = [...new Set(logs.map((item) => item.entity_type))];
  const actionOptions = [...new Set(logs.map((item) => item.action))];

  return (
    <div>
      <h2>Audit Logs</h2>
      {error && <div className="error card">{error}</div>}
      <div className="card">
        <h3>Log list</h3>
        <div className="filters-row">
          <select value={entityType} onChange={(e) => setEntityType(e.target.value)}>
            <option value="all">All entity_type</option>
            {entityOptions.map((opt) => (
              <option key={opt} value={opt}>{opt}</option>
            ))}
          </select>
          <select value={action} onChange={(e) => setAction(e.target.value)}>
            <option value="all">All action</option>
            {actionOptions.map((opt) => (
              <option key={opt} value={opt}>{opt}</option>
            ))}
          </select>
        </div>
        <table>
          <thead>
            <tr>
              <th>entity_type</th>
              <th>entity_id</th>
              <th>action</th>
              <th>actor_user_id</th>
              <th>created_at</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((log) => (
              <tr key={log.id}>
                <td>{log.entity_type}</td>
                <td>{log.entity_id}</td>
                <td>{log.action}</td>
                <td>{log.actor_user_id ?? "-"}</td>
                <td>{new Date(log.created_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
