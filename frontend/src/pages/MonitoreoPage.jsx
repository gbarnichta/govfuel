import { useEffect, useMemo, useState } from "react";
import { apiRequest } from "../api";

const CURRENCY = new Intl.NumberFormat("es-DO", {
  style: "currency",
  currency: "DOP",
  maximumFractionDigits: 2,
});

export default function MonitoreoPage() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest("/monitoring/overview")
      .then(setData)
      .catch((e) => setError(e.message));
  }, []);

  const resumen = useMemo(() => data?.resumen_nacional || {}, [data]);

  return (
    <div>
      <h2>Centro de monitoreo</h2>
      {error && <div className="card error">{error}</div>}
      {!data && !error && <div className="card">Cargando estado de servicios...</div>}

      {data && (
        <>
          <div className="card">
            <h3>Estado de servicios</h3>
            <table>
              <thead>
                <tr>
                  <th>Servicio</th>
                  <th>Host</th>
                  <th>Puerto</th>
                  <th>Estado</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(data.servicios).map(([servicio, estado]) => (
                  <tr key={servicio}>
                    <td>{servicio}</td>
                    <td>{estado.host}</td>
                    <td>{estado.port}</td>
                    <td>{estado.estado}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="card">
            <h3>Indicadores operativos</h3>
            <div className="grid-2">
              <p>Vehículos activos: <strong>{resumen.vehiculos_activos || 0}</strong></p>
              <p>Estaciones activas: <strong>{resumen.estaciones_activas || 0}</strong></p>
              <p>Transacciones/minuto: <strong>{resumen.transacciones_por_minuto || 0}</strong></p>
              <p>Alertas abiertas: <strong>{resumen.alertas_fraude_abiertas || 0}</strong></p>
              <p>Litros consumidos: <strong>{(resumen.litros_consumidos || 0).toFixed(2)}</strong></p>
              <p>Gasto total: <strong>{CURRENCY.format(resumen.gasto_total_dop || 0)}</strong></p>
            </div>
          </div>

          <div className="card">
            <h3>Errores recientes</h3>
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Evento</th>
                  <th>Ruta</th>
                  <th>Resultado</th>
                  <th>Fecha</th>
                </tr>
              </thead>
              <tbody>
                {(data.errores_recientes || []).map((item) => (
                  <tr key={item.id}>
                    <td>{item.id}</td>
                    <td>{item.evento}</td>
                    <td>{item.ruta}</td>
                    <td>{item.resultado}</td>
                    <td>{new Date(item.fecha).toLocaleString("es-DO", { timeZone: "America/Santo_Domingo" })}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
