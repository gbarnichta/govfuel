import { useEffect, useMemo, useState } from "react";
import { apiRequest } from "../api";

const EMPTY_FORM = {
  transaction_uid: "",
  vehicle_id: "",
  station_id: "",
  liters: "",
  price_per_liter: "",
  odometer: "",
  transaction_time: "",
  gps_lat: "",
  gps_lon: "",
  status: "pending",
  rejection_reason: "",
  receipt_number: "",
  receipt_image_url: "",
};

export default function TransactionsPage({ currentUser }) {
  const isAdmin = currentUser?.is_admin;
  const [transactions, setTransactions] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [stations, setStations] = useState([]);
  const [selected, setSelected] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [editingId, setEditingId] = useState(null);
  const [statusFilter, setStatusFilter] = useState("all");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [error, setError] = useState("");

  const loadAll = async () => {
    const [tx, vs, ss] = await Promise.all([
      apiRequest("/transactions"),
      apiRequest("/vehicles"),
      apiRequest("/stations"),
    ]);
    setTransactions(tx);
    setVehicles(vs);
    setStations(ss);
  };

  useEffect(() => {
    loadAll().catch((e) => setError(e.message));
  }, []);

  const filtered = useMemo(() => {
    return transactions.filter((tx) => {
      const byStatus = statusFilter === "all" || tx.status === statusFilter;
      const txDate = tx.transaction_time ? new Date(tx.transaction_time) : null;
      const byStart = !startDate || (txDate && txDate >= new Date(`${startDate}T00:00:00`));
      const byEnd = !endDate || (txDate && txDate <= new Date(`${endDate}T23:59:59`));
      return byStatus && byStart && byEnd;
    });
  }, [transactions, statusFilter, startDate, endDate]);

  const setField = (name, value) => setForm((prev) => ({ ...prev, [name]: value }));

  const resetForm = () => {
    setForm(EMPTY_FORM);
    setEditingId(null);
  };

  const submit = async (e) => {
    e.preventDefault();
    setError("");

    const payload = {
      ...form,
      vehicle_id: Number(form.vehicle_id),
      station_id: Number(form.station_id),
      liters: Number(form.liters),
      price_per_liter: Number(form.price_per_liter),
      odometer: Number(form.odometer),
      gps_lat: Number(form.gps_lat),
      gps_lon: Number(form.gps_lon),
      rejection_reason: form.rejection_reason || null,
      receipt_number: form.receipt_number || null,
      receipt_image_url: form.receipt_image_url || null,
    };

    try {
      if (editingId) {
        await apiRequest(`/transactions/${editingId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
      } else {
        await apiRequest("/transactions", {
          method: "POST",
          body: JSON.stringify(payload),
        });
      }
      resetForm();
      await loadAll();
    } catch (err) {
      setError(err.message);
    }
  };

  const startEdit = (tx) => {
    setEditingId(tx.id);
    setForm({
      transaction_uid: tx.transaction_uid,
      vehicle_id: String(tx.vehicle_id),
      station_id: String(tx.station_id),
      liters: String(tx.liters),
      price_per_liter: String(tx.price_per_liter),
      odometer: String(tx.odometer),
      transaction_time: tx.transaction_time?.slice(0, 16) || "",
      gps_lat: String(tx.gps_lat),
      gps_lon: String(tx.gps_lon),
      status: tx.status,
      rejection_reason: tx.rejection_reason || "",
      receipt_number: tx.receipt_number || "",
      receipt_image_url: tx.receipt_image_url || "",
    });
  };

  const remove = async (id) => {
    if (!window.confirm("¿Eliminar esta transacción?")) return;
    setError("");
    try {
      await apiRequest(`/transactions/${id}`, { method: "DELETE" });
      if (editingId === id) resetForm();
      if (selected?.id === id) setSelected(null);
      await loadAll();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <h2>Transacciones de combustible</h2>

      {isAdmin && (
        <form className="card" onSubmit={submit}>
          <h3>{editingId ? "Editar transacción" : "Crear transacción"}</h3>
          <div className="grid-2">
            <input value={form.transaction_uid} onChange={(e) => setField("transaction_uid", e.target.value)} placeholder="UID de transacción" required />
            <input type="datetime-local" value={form.transaction_time} onChange={(e) => setField("transaction_time", e.target.value)} required />

            <select value={form.vehicle_id} onChange={(e) => setField("vehicle_id", e.target.value)} required>
              <option value="">Seleccione vehículo</option>
              {vehicles.map((v) => (
                <option key={v.id} value={v.id}>{v.id} - {v.plate_number}</option>
              ))}
            </select>
            <select value={form.station_id} onChange={(e) => setField("station_id", e.target.value)} required>
              <option value="">Seleccione estación</option>
              {stations.map((s) => (
                <option key={s.id} value={s.id}>{s.id} - {s.station_code}</option>
              ))}
            </select>

            <input type="number" step="0.01" value={form.liters} onChange={(e) => setField("liters", e.target.value)} placeholder="Litros" required />
            <input type="number" step="0.0001" value={form.price_per_liter} onChange={(e) => setField("price_per_liter", e.target.value)} placeholder="Precio por litro" required />
            <input type="number" step="0.01" value={form.odometer} onChange={(e) => setField("odometer", e.target.value)} placeholder="Odómetro" required />
            <select value={form.status} onChange={(e) => setField("status", e.target.value)}>
              <option value="pending">pendiente</option>
              <option value="approved">aprobada</option>
              <option value="rejected">rechazada</option>
              <option value="reversed">revertida</option>
            </select>

            <input type="number" step="0.000001" value={form.gps_lat} onChange={(e) => setField("gps_lat", e.target.value)} placeholder="GPS latitud" required />
            <input type="number" step="0.000001" value={form.gps_lon} onChange={(e) => setField("gps_lon", e.target.value)} placeholder="GPS longitud" required />
            <input value={form.receipt_number} onChange={(e) => setField("receipt_number", e.target.value)} placeholder="Número de recibo" />
            <input value={form.receipt_image_url} onChange={(e) => setField("receipt_image_url", e.target.value)} placeholder="URL imagen de recibo" />
            <input className="span-2" value={form.rejection_reason} onChange={(e) => setField("rejection_reason", e.target.value)} placeholder="Motivo de rechazo" />
          </div>
          {error && <div className="error">{error}</div>}
          <div className="actions-row">
            <button type="submit">{editingId ? "Actualizar" : "Crear"}</button>
            {editingId && (
              <button type="button" className="btn-secondary" onClick={resetForm}>
                Cancelar
              </button>
            )}
          </div>
        </form>
      )}

      {!isAdmin && error && <div className="error card">{error}</div>}

      <div className="card">
        <h3>Listado de transacciones</h3>
        <div className="filters-row">
          <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="all">Todos los estados</option>
            <option value="pending">pendiente</option>
            <option value="approved">aprobada</option>
            <option value="rejected">rechazada</option>
            <option value="reversed">revertida</option>
          </select>
          <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
          <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
        </div>
        <table>
          <thead>
            <tr>
              <th>UID</th>
              <th>Vehículo</th>
              <th>Estación</th>
              <th>Litros</th>
              <th>Monto total</th>
              <th>Estado</th>
              <th>Fecha/hora</th>
              {isAdmin && <th>Acciones</th>}
            </tr>
          </thead>
          <tbody>
            {filtered.map((t) => (
              <tr key={t.id} onClick={() => setSelected(t)} className="row-clickable">
                <td>{t.transaction_uid}</td>
                <td>{t.vehicle_id}</td>
                <td>{t.station_id}</td>
                <td>{t.liters}</td>
                <td>{t.total_amount}</td>
                <td>{t.status}</td>
                <td>{new Date(t.transaction_time).toLocaleString("es-DO", { timeZone: "America/Santo_Domingo" })}</td>
                {isAdmin && (
                  <td>
                    <div className="actions-row" onClick={(e) => e.stopPropagation()}>
                      <button className="btn-secondary" onClick={() => startEdit(t)}>Editar</button>
                      <button className="btn-danger" onClick={() => remove(t.id)}>Eliminar</button>
                    </div>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {selected && (
        <div className="card">
          <h3>Detalle de transacción</h3>
          <pre>{JSON.stringify(selected, null, 2)}</pre>
        </div>
      )}
    </div>
  );
}
