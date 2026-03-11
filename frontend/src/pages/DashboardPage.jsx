import { useEffect, useState } from "react";
import { apiRequest } from "../api";

const CURRENCY = new Intl.NumberFormat("es-DO", {
  style: "currency",
  currency: "DOP",
  maximumFractionDigits: 2,
});

export default function DashboardPage({ currentUser }) {
  const [health, setHealth] = useState("verificando...");
  const [summary, setSummary] = useState(null);

  useEffect(() => {
    apiRequest("/health")
      .then((d) => setHealth(d.status))
      .catch(() => setHealth("no disponible"));

    apiRequest("/dashboard/national-summary")
      .then(setSummary)
      .catch(() => setSummary(null));
  }, []);

  return (
    <div>
      <h2>Panel principal</h2>
      <div className="card">
        <p>
          Salud API: <strong>{health}</strong>
        </p>
        <p>
          Sesión activa: <strong>{currentUser.email}</strong> ({currentUser.is_admin ? "Administrador" : "Usuario"})
        </p>
        <p>Utiliza el menú lateral para gestionar combustible institucional y revisar monitoreo operativo.</p>
      </div>

      {summary && (
        <div className="card">
          <h3>Resumen rápido nacional</h3>
          <div className="grid-2">
            <p>Vehículos activos: <strong>{summary.vehiculos_activos}</strong></p>
            <p>Estaciones activas: <strong>{summary.estaciones_activas}</strong></p>
            <p>Transacciones totales: <strong>{summary.transacciones_totales}</strong></p>
            <p>Alertas abiertas: <strong>{summary.alertas_fraude_abiertas}</strong></p>
            <p>Litros consumidos: <strong>{summary.litros_consumidos.toFixed(2)}</strong></p>
            <p>Gasto total: <strong>{CURRENCY.format(summary.gasto_total_dop)}</strong></p>
          </div>
        </div>
      )}
    </div>
  );
}
