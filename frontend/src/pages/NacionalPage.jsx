import { useEffect, useState } from "react";
import { apiRequest } from "../api";

const CURRENCY = new Intl.NumberFormat("es-DO", {
  style: "currency",
  currency: "DOP",
  maximumFractionDigits: 2,
});

export default function NacionalPage() {
  const [summary, setSummary] = useState(null);
  const [instituciones, setInstituciones] = useState([]);
  const [estaciones, setEstaciones] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      apiRequest("/dashboard/national-summary"),
      apiRequest("/dashboard/consumption-by-institution"),
      apiRequest("/dashboard/consumption-by-station"),
    ])
      .then(([a, b, c]) => {
        setSummary(a);
        setInstituciones(b);
        setEstaciones(c);
      })
      .catch((e) => setError(e.message));
  }, []);

  return (
    <div>
      <h2>Operación nacional</h2>
      {error && <div className="card error">{error}</div>}
      {!summary && !error && <div className="card">Cargando tablero nacional...</div>}

      {summary && (
        <>
          <div className="card">
            <h3>Indicadores país</h3>
            <div className="grid-2">
              <p>Vehículos activos: <strong>{summary.vehiculos_activos}</strong></p>
              <p>Estaciones activas: <strong>{summary.estaciones_activas}</strong></p>
              <p>Transacciones totales: <strong>{summary.transacciones_totales}</strong></p>
              <p>Transacciones/minuto: <strong>{summary.transacciones_por_minuto}</strong></p>
              <p>Litros consumidos: <strong>{summary.litros_consumidos.toFixed(2)}</strong></p>
              <p>Gasto total: <strong>{CURRENCY.format(summary.gasto_total_dop)}</strong></p>
            </div>
          </div>

          <div className="card">
            <h3>Consumo por institución</h3>
            <table>
              <thead>
                <tr>
                  <th>Institución</th>
                  <th>Transacciones</th>
                  <th>Litros</th>
                  <th>Monto (DOP)</th>
                </tr>
              </thead>
              <tbody>
                {instituciones.map((row) => (
                  <tr key={row.institucion}>
                    <td>{row.institucion}</td>
                    <td>{row.transacciones}</td>
                    <td>{row.litros.toFixed(2)}</td>
                    <td>{CURRENCY.format(row.monto_dop)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="card">
            <h3>Consumo por estación</h3>
            <table>
              <thead>
                <tr>
                  <th>Código</th>
                  <th>Estación</th>
                  <th>Transacciones</th>
                  <th>Litros</th>
                  <th>Monto (DOP)</th>
                </tr>
              </thead>
              <tbody>
                {estaciones.map((row) => (
                  <tr key={row.station_code}>
                    <td>{row.station_code}</td>
                    <td>{row.station_name}</td>
                    <td>{row.transacciones}</td>
                    <td>{row.litros.toFixed(2)}</td>
                    <td>{CURRENCY.format(row.monto_dop)}</td>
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
