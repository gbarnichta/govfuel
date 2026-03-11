import { useEffect, useState } from "react";
import { apiRequest } from "../api";

const FORM_INICIAL = {
  name: "",
  code: "",
  type: "ministerio",
  province: "",
  municipality: "",
  is_pilot: false,
  is_active: true,
};

export default function InstitucionesPage({ currentUser }) {
  const isAdmin = currentUser?.is_admin;
  const [items, setItems] = useState([]);
  const [form, setForm] = useState(FORM_INICIAL);
  const [error, setError] = useState("");

  const cargar = async () => {
    const data = await apiRequest("/institutions?only_active=false");
    setItems(data);
  };

  useEffect(() => {
    cargar().catch((e) => setError(e.message));
  }, []);

  const setField = (name, value) => setForm((prev) => ({ ...prev, [name]: value }));

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await apiRequest("/institutions", {
        method: "POST",
        body: JSON.stringify(form),
      });
      setForm(FORM_INICIAL);
      await cargar();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <h2>Instituciones</h2>

      {isAdmin && (
        <form className="card" onSubmit={submit}>
          <h3>Registrar institución</h3>
          <div className="grid-2">
            <input value={form.name} onChange={(e) => setField("name", e.target.value)} placeholder="Nombre" required />
            <input value={form.code} onChange={(e) => setField("code", e.target.value)} placeholder="Código" required />
            <input value={form.type} onChange={(e) => setField("type", e.target.value)} placeholder="Tipo" required />
            <input value={form.province} onChange={(e) => setField("province", e.target.value)} placeholder="Provincia" />
            <input value={form.municipality} onChange={(e) => setField("municipality", e.target.value)} placeholder="Municipio" />
            <label>
              <input
                type="checkbox"
                checked={form.is_pilot}
                onChange={(e) => setField("is_pilot", e.target.checked)}
              />{" "}
              Piloto
            </label>
            <label>
              <input
                type="checkbox"
                checked={form.is_active}
                onChange={(e) => setField("is_active", e.target.checked)}
              />{" "}
              Activa
            </label>
          </div>
          {error && <div className="error">{error}</div>}
          <button type="submit">Guardar institución</button>
        </form>
      )}

      <div className="card">
        <h3>Listado institucional</h3>
        {error && <p className="error">{error}</p>}
        <table>
          <thead>
            <tr>
              <th>Nombre</th>
              <th>Código</th>
              <th>Tipo</th>
              <th>Provincia</th>
              <th>Municipio</th>
              <th>Estado</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.id}>
                <td>{item.name}</td>
                <td>{item.code}</td>
                <td>{item.type}</td>
                <td>{item.province || "-"}</td>
                <td>{item.municipality || "-"}</td>
                <td>{item.is_active ? "Activa" : "Inactiva"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
