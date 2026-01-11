import { Link, Outlet } from "react-router-dom";

const AdminLayout = () => {
  return (
    <div
      style={{
        display: "flex",
        width: "100vw",
        height: "100vh",
        overflow: "hidden",
      }}
    >
      
      <aside
        style={{
          width: "240px",
          backgroundColor: "#0f172a",
          color: "#fff",
          padding: "20px",
          flexShrink: 0,
        }}
      >
        <h2 style={{ marginBottom: "30px" }}>Kargo Yönetimi</h2>

        <nav style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
          <Link to="/admin/dashboard">Kontrol Paneli</Link>
          <Link to="/admin/routes">Rotalar</Link>
          <Link to="/admin/stations">İstasyonlar</Link>
        </nav>
      </aside>

      
      <main
        style={{
          flexGrow: 1,
          backgroundColor: "#f1f5f9",
          padding: "24px",
          overflowY: "auto",
        }}
      >
        <Outlet />
      </main>
    </div>
  );
};

export default AdminLayout;

