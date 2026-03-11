import { useEffect, useMemo, useState } from "react";
import { apiRequest } from "../api";

const EMPTY_FORM = {
  plate_number: "",
  vin: "",
  agency_name: "",
  driver_name: "",
  fuel_type: "diesel",
  tank_capacity_liters: "",
  status: "active",
  odometer: "0",
  card_identifier: "",
};

export default function VehiclesPage({ currentUser }) {
  const isAdmin = currentUser?.is_admin;
  const [vehicles, setVehicles] = useState([]);
  const [form, setForm] = useState(EMPTY_FORM);
  const [editingId, setEditingId] = useState(null);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [error, setError] = useState("");

  const loadVehicles = async () => {
    const data = await apiRequest("/vehicles");
    setVehicles(data);
  };

  useEffect(() => {
    loadVehicles().catch((e) => setError(e.message));
  }, []);

  const filtered = useMemo(() => {
    return vehicles.filter((vehicle) => {
      const matchSearch = vehicle.plate_number.toLowerCase().includes(search.toLowerCase());
      const matchStatus = statusFilter === "all" || vehicle.status === statusFilter;
      return matchSearch && matchStatus;
    });
  }, [vehicles, search, statusFilter]);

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
      vin: form.vin || null,
      card_identifier: form.card_identifier || null,
      tank_capacity_liters: Number(form.tank_capacity_liters),
      odometer: Number(form.odometer),
    };

    try {
      if (editingId) {
        await apiRequest(`/vehicles/${editingId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
      } else {
        await apiRequest("/vehicles", {
          method: "POST",
          body: JSON.stringify(payload),
        });
      }
      resetForm();
      await loadVehicles();
    } catch (err) {
      setError(err.message);
    }
  };

  const startEdit = (vehicle) => {
    setEditingId(vehicle.id);
    setForm({
      plate_number: vehicle.plate_number,
      vin: vehicle.vin || "",
      agency_name: vehicle.agency_name,
      driver_name: vehicle.driver_name,
      fuel_type: vehicle.fuel_type,
      tank_capacity_liters: String(vehicle.tank_capacity_liters),
      status: vehicle.status,
      odometer: String(vehicle.odometer),
      card_identifier: vehicle.card_identifier || "",
    });
  };

  const remove = async (id) => {
    if (!window.confirm("¿Eliminar este vehículo?")) return;
    setError("");
    try {
      await apiRequest(`/vehicles/${id}`, { method: "DELETE" });
      if (editingId === id) resetForm();
      await loadVehicles();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <h2>Vehículos</h2>

      {isAdmin && (
        <form className="card" onSubmit={submit}>
          <h3>{editingId ? "Editar vehículo" : "Crear vehículo"}</h3>
          <div className="grid-2">
            <input value={form.plate_number} onChange={(e) => setField("plate_number", e.target.value)} placeholder="Placa" required />
            <input value={form.vin} onChange={(e) => setField("vin", e.target.value)} placeholder="VIN (opcional)" />
            <input value={form.agency_name} onChange={(e) => setField("agency_name", e.target.value)} placeholder="Institución" required />
            <input value={form.driver_name} onChange={(e) => setField("driver_name", e.target.value)} placeholder="Conductor" required />
            <input value={form.fuel_type} onChange={(e) => setField("fuel_type", e.target.value)} placeholder="Tipo de combustible" required />
            <input type="number" step="0.01" value={form.tank_capacity_liters} onChange={(e) => setField("tank_capacity_liters", e.target.value)} placeholder="Capacidad de tanque (litros)" required />
            <select value={form.status} onChange={(e) => setField("status", e.target.value)}>
              <option value="active">activo</option>
              <option value="suspended">suspendido</option>
              <option value="retired">retirado</option>
            </select>
            <input type="number" step="0.01" value={form.odometer} onChange={(e) => setField("odometer", e.target.value)} placeholder="Odómetro" required />
            <input value={form.card_identifier} onChange={(e) => setField("card_identifier", e.target.value)} placeholder="Identificador de tarjeta (opcional)" />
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
        <h3>Listado de vehículos</h3>
        <div className="filters-row">
          <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Buscar por placa" />
          <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="all">Todos los estados</option>
            <option value="active">activo</option>
            <option value="suspended">suspendido</option>
            <option value="retired">retirado</option>
          </select>
        </div>
        <table>
          <thead>
            <tr>
              <th>Placa</th>
              <th>Conductor</th>
              <th>Combustible</th>
              <th>Capacidad (L)</th>
              <th>Estado</th>
              <th>Odómetro</th>
              {isAdmin && <th>Acciones</th>}
            </tr>
          </thead>
          <tbody>
            {filtered.map((v) => (
              <tr key={v.id}>
                <td>{v.plate_number}</td>
                <td>{v.driver_name}</td>
                <td>{v.fuel_type}</td>
                <td>{v.tank_capacity_liters}</td>
                <td>{v.status}</td>
                <td>{v.odometer}</td>
                {isAdmin && (
                  <td>
                    <div className="actions-row">
                      <button className="btn-secondary" onClick={() => startEdit(v)}>Editar</button>
                      <button className="btn-danger" onClick={() => remove(v.id)}>Eliminar</button>
                    </div>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
