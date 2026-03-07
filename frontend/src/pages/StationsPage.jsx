import { useEffect, useMemo, useState } from "react";
import { apiRequest } from "../api";

const EMPTY_FORM = {
  station_code: "",
  station_name: "",
  brand: "",
  address: "",
  region: "",
  gps_lat: "",
  gps_lon: "",
  is_active: true,
};

export default function StationsPage({ currentUser }) {
  const isAdmin = currentUser?.is_admin;
  const [stations, setStations] = useState([]);
  const [form, setForm] = useState(EMPTY_FORM);
  const [editingId, setEditingId] = useState(null);
  const [search, setSearch] = useState("");
  const [activeFilter, setActiveFilter] = useState("all");
  const [error, setError] = useState("");

  const loadStations = async () => {
    const data = await apiRequest("/stations");
    setStations(data);
  };

  useEffect(() => {
    loadStations().catch((e) => setError(e.message));
  }, []);

  const filtered = useMemo(() => {
    return stations.filter((station) => {
      const searchText = search.toLowerCase();
      const matchSearch =
        station.station_name.toLowerCase().includes(searchText) ||
        station.station_code.toLowerCase().includes(searchText);
      const matchActive =
        activeFilter === "all" ||
        (activeFilter === "active" && station.is_active) ||
        (activeFilter === "inactive" && !station.is_active);
      return matchSearch && matchActive;
    });
  }, [stations, search, activeFilter]);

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
      gps_lat: Number(form.gps_lat),
      gps_lon: Number(form.gps_lon),
      is_active: Boolean(form.is_active),
    };

    try {
      if (editingId) {
        await apiRequest(`/stations/${editingId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
      } else {
        await apiRequest("/stations", {
          method: "POST",
          body: JSON.stringify(payload),
        });
      }
      resetForm();
      await loadStations();
    } catch (err) {
      setError(err.message);
    }
  };

  const startEdit = (station) => {
    setEditingId(station.id);
    setForm({
      station_code: station.station_code,
      station_name: station.station_name,
      brand: station.brand,
      address: station.address,
      region: station.region,
      gps_lat: String(station.gps_lat),
      gps_lon: String(station.gps_lon),
      is_active: station.is_active,
    });
  };

  const remove = async (id) => {
    if (!window.confirm("Delete this station?")) return;
    setError("");
    try {
      await apiRequest(`/stations/${id}`, { method: "DELETE" });
      if (editingId === id) resetForm();
      await loadStations();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <h2>Stations</h2>

      {isAdmin && (
        <form className="card" onSubmit={submit}>
          <h3>{editingId ? "Edit station" : "Create station"}</h3>
          <div className="grid-2">
            <input value={form.station_code} onChange={(e) => setField("station_code", e.target.value)} placeholder="Station code" required />
            <input value={form.station_name} onChange={(e) => setField("station_name", e.target.value)} placeholder="Station name" required />
            <input value={form.brand} onChange={(e) => setField("brand", e.target.value)} placeholder="Brand" required />
            <input value={form.region} onChange={(e) => setField("region", e.target.value)} placeholder="Region" required />
            <input value={form.address} onChange={(e) => setField("address", e.target.value)} placeholder="Address" required />
            <select value={String(form.is_active)} onChange={(e) => setField("is_active", e.target.value === "true")}>
              <option value="true">Active</option>
              <option value="false">Inactive</option>
            </select>
            <input type="number" step="0.000001" value={form.gps_lat} onChange={(e) => setField("gps_lat", e.target.value)} placeholder="GPS lat" required />
            <input type="number" step="0.000001" value={form.gps_lon} onChange={(e) => setField("gps_lon", e.target.value)} placeholder="GPS lon" required />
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
        <h3>Station list</h3>
        <div className="filters-row">
          <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search by station_name or station_code" />
          <select value={activeFilter} onChange={(e) => setActiveFilter(e.target.value)}>
            <option value="all">All</option>
            <option value="active">Active</option>
            <option value="inactive">Inactive</option>
          </select>
        </div>
        <table>
          <thead>
            <tr>
              <th>station_code</th>
              <th>station_name</th>
              <th>brand</th>
              <th>region</th>
              <th>is_active</th>
              {isAdmin && <th>actions</th>}
            </tr>
          </thead>
          <tbody>
            {filtered.map((s) => (
              <tr key={s.id}>
                <td>{s.station_code}</td>
                <td>{s.station_name}</td>
                <td>{s.brand}</td>
                <td>{s.region}</td>
                <td>{s.is_active ? "true" : "false"}</td>
                {isAdmin && (
                  <td>
                    <div className="actions-row">
                      <button className="btn-secondary" onClick={() => startEdit(s)}>Edit</button>
                      <button className="btn-danger" onClick={() => remove(s.id)}>Delete</button>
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
