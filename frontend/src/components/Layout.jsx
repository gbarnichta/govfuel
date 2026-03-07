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
        <div className="user-role">{currentUser?.is_admin ? "Admin" : "User"}</div>
        <nav>
          <Link to="/">Dashboard</Link>
          <Link to="/vehicles">Vehicles</Link>
          <Link to="/stations">Stations</Link>
          <Link to="/transactions">Transactions</Link>
          <Link to="/audit-logs">Audit Logs</Link>
        </nav>
        <button onClick={logout}>Logout</button>
      </aside>
      <main>{children}</main>
    </div>
  );
}
