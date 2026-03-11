import { useEffect, useState } from "react";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import { getCurrentUser } from "./api";
import Layout from "./components/Layout";
import AuditLogsPage from "./pages/AuditLogsPage";
import DashboardPage from "./pages/DashboardPage";
import InstitucionesPage from "./pages/InstitucionesPage";
import LoginPage from "./pages/LoginPage";
import MonitoreoPage from "./pages/MonitoreoPage";
import NacionalPage from "./pages/NacionalPage";
import StationsPage from "./pages/StationsPage";
import TransactionsPage from "./pages/TransactionsPage";
import VehiclesPage from "./pages/VehiclesPage";

function ProtectedRoute({ children }) {
  const token = localStorage.getItem("token");
  const location = useLocation();

  if (!token) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  return children;
}

function AppShell() {
  const [currentUser, setCurrentUser] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getCurrentUser()
      .then(setCurrentUser)
      .catch((e) => {
        setError(e.message);
        localStorage.removeItem("token");
      });
  }, []);

  if (error) {
    return <Navigate to="/login" replace />;
  }

  if (!currentUser) {
    return (
      <div className="card">
        <p>Cargando sesión...</p>
      </div>
    );
  }

  return (
    <Layout currentUser={currentUser}>
      <Routes>
        <Route path="/" element={<DashboardPage currentUser={currentUser} />} />
        <Route path="/vehicles" element={<VehiclesPage currentUser={currentUser} />} />
        <Route path="/stations" element={<StationsPage currentUser={currentUser} />} />
        <Route path="/transactions" element={<TransactionsPage currentUser={currentUser} />} />
        <Route path="/audit-logs" element={<AuditLogsPage currentUser={currentUser} />} />
        <Route path="/instituciones" element={<InstitucionesPage currentUser={currentUser} />} />
        <Route path="/nacional" element={<NacionalPage currentUser={currentUser} />} />
        <Route path="/operacion/monitoreo" element={<MonitoreoPage currentUser={currentUser} />} />
      </Routes>
    </Layout>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/*"
        element={
          <ProtectedRoute>
            <AppShell />
          </ProtectedRoute>
        }
      />
    </Routes>
  );
}
