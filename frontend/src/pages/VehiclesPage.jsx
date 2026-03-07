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
    if (!window.confirm("Delete this vehicle?")) return;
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
      <h2>Vehicles</h2>

      {isAdmin && (
        <form className="card" onSubmit={submit}>
          <h3>{editingId ? "Edit vehicle" : "Create vehicle"}</h3>
          <div className="grid-2">
            <input value={form.plate_number} onChange={(e) => setField("plate_number", e.target.value)} placeholder="Plate number" required />
            <input value={form.vin} onChange={(e) => setField("vin", e.target.value)} placeholder="VIN (optional)" />
            <input value={form.agency_name} onChange={(e) => setField("agency_name", e.target.value)} placeholder="Agency name" required />
            <input value={form.driver_name} onChange={(e) => setField("driver_name", e.target.value)} placeholder="Driver name" required />
            <input value={form.fuel_type} onChange={(e) => setField("fuel_type", e.target.value)} placeholder="Fuel type" required />
            <input type="number" step="0.01" value={form.tank_capacity_liters} onChange={(e) => setField("tank_capacity_liters", e.target.value)} placeholder="Tank capacity liters" required />
            <select value={form.status} onChange={(e) => setField("status", e.target.value)}>
              <option value="active">active</option>
              <option value="suspended">suspended</option>
              <option value="retired">retired</option>
            </select>
            <input type="number" step="0.01" value={form.odometer} onChange={(e) => setField("odometer", e.target.value)} placeholder="Odometer" required />
            <input value={form.card_identifier} onChange={(e) => setField("card_identifier", e.target.value)} placeholder="Card identifier (optional)" />
          </div>
          {error && <div className="error">{error}</div>}
          <div className="actions-row">
            <button type="submit">{editingId ? "Update" : "Create"}</button>
            {editingId && (
              <button type="button" className="btn-secondary" onClick={resetForm}>
                Cancel
              </button>
            )}
          </div>
        </form>
      )}

      {!isAdmin && error && <div className="error card">{error}</div>}

      <div className="card">
        <h3>Vehicle list</h3>
        <div className="filters-row">
          <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search by plate_number" />
          <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="all">All statuses</option>
            <option value="active">active</option>
            <option value="suspended">suspended</option>
            <option value="retired">retired</option>
          </select>
        </div>
        <table>
          <thead>
            <tr>
              <th>plate_number</th>
              <th>driver_name</th>
              <th>fuel_type</th>
              <th>tank_capacity_liters</th>
              <th>status</th>
              <th>odometer</th>
              {isAdmin && <th>actions</th>}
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
                      <button className="btn-secondary" onClick={() => startEdit(v)}>Edit</button>
                      <button className="btn-danger" onClick={() => remove(v.id)}>Delete</button>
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
