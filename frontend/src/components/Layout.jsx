import { Link, useNavigate } from "react-router-dom";

export default function Layout({ children, currentUser }) {
  const navigate = useNavigate();

  const logout = () => {
    localStorage.removeItem("token");
    navigate("/login");
  };

  return (
    <div className="shell">
      <aside>
        <h1>GovFuel</h1>
        <div className="user-role">{currentUser?.is_admin ? "Administrador" : "Usuario"}</div>
        <nav>
          <Link to="/">Panel</Link>
          <Link to="/vehicles">Vehículos</Link>
          <Link to="/stations">Estaciones</Link>
          <Link to="/transactions">Transacciones</Link>
          <Link to="/audit-logs">Auditoría</Link>
          <Link to="/instituciones">Instituciones</Link>
          <Link to="/nacional">Operación nacional</Link>
          <Link to="/operacion/monitoreo">Centro de monitoreo</Link>
        </nav>
        <button onClick={logout}>Cerrar sesión</button>
      </aside>
      <main>{children}</main>
    </div>
  );
}
