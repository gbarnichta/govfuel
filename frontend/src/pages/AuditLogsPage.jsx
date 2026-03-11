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
        <h2>Bitácora de auditoría</h2>
        <p className="error">Solo administradores pueden acceder.</p>
      </div>
    );
  }

  const entityOptions = [...new Set(logs.map((item) => item.entity_type))];
  const actionOptions = [...new Set(logs.map((item) => item.action))];

  return (
    <div>
      <h2>Bitácora de auditoría</h2>
      {error && <div className="error card">{error}</div>}
      <div className="card">
        <h3>Listado de eventos</h3>
        <div className="filters-row">
          <select value={entityType} onChange={(e) => setEntityType(e.target.value)}>
            <option value="all">Todos los tipos</option>
            {entityOptions.map((opt) => (
              <option key={opt} value={opt}>{opt}</option>
            ))}
          </select>
          <select value={action} onChange={(e) => setAction(e.target.value)}>
            <option value="all">Todas las acciones</option>
            {actionOptions.map((opt) => (
              <option key={opt} value={opt}>{opt}</option>
            ))}
          </select>
        </div>
        <table>
          <thead>
            <tr>
              <th>Entidad</th>
              <th>ID entidad</th>
              <th>Acción</th>
              <th>Usuario actor</th>
              <th>Fecha</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((log) => (
              <tr key={log.id}>
                <td>{log.entity_type}</td>
                <td>{log.entity_id}</td>
                <td>{log.action}</td>
                <td>{log.actor_user_id ?? "-"}</td>
                <td>{new Date(log.created_at).toLocaleString("es-DO", { timeZone: "America/Santo_Domingo" })}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
