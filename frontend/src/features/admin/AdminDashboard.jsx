import { useEffect, useState } from "react";
import { getAdminSummary } from "../../services/admin.service";



const StatCard = ({ title, value, icon }) => (
  <div
    style={{
      background: "linear-gradient(180deg, #ffffff, #f8fafc)",
      borderRadius: "20px",
      padding: "26px",
      boxShadow: "0 18px 40px rgba(15,23,42,0.08)",
      minWidth: "220px",
      border: "1px solid #e5e7eb",
      display: "flex",
      alignItems: "center",
      gap: "18px",
    }}
  >
    <div style={{ fontSize: "34px" }}>{icon}</div>

    <div>
      <p
        style={{
          fontSize: "14px",
          color: "#64748b",
          marginBottom: "6px",
          fontWeight: 500,
        }}
      >
        {title}
      </p>
      <h2
        style={{
          fontSize: "28px",
          fontWeight: 700,
          color: "#0f172a",
        }}
      >
        {value}
      </h2>
    </div>
  </div>
);



const AdminDashboard = () => {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const data = await getAdminSummary();
        setSummary(data);
      } catch (err) {
        console.error("Admin summary alınamadı", err);
      } finally {
        setLoading(false);
      }
    };

    fetchSummary();
  }, []);

  if (loading) {
    return <p>Yükleniyor...</p>;
  }

  return (
    <>
     
      <h1
        style={{
          fontSize: 32,
          fontWeight: 800,
          color: "#0f172a",
          marginBottom: 32,
        }}
      >
        Yönetici Kontrol Paneli
      </h1>

      
      <div
        style={{
          display: "flex",
          gap: 24,
          flexWrap: "wrap",
          marginBottom: 52,
        }}
      >
        <StatCard
          icon="🧾"
          title="Toplam Sefer"
          value={summary?.total_runs ?? 0}
        />

        <StatCard
          icon="🚦"
          title="Aktif Sefer"
          value={summary?.has_active_run ? "Var" : "Yok"}
        />

        <StatCard
          icon="🚚"
          title="Toplam Araç"
          value={summary?.total_vehicles ?? 0}
        />

        <StatCard
          icon="🛣️"
          title="Toplam Km"
          value={
            typeof summary?.total_km === "number"
              ? summary.total_km.toFixed(1)
              : "0.0"
          }
        />

        <StatCard
          icon="💰"
          title="Toplam Maliyet"
          value={`${(summary?.total_cost ?? 0).toFixed(2)} ₺`}
        />
      </div>

      
      <div
        style={{
          background: "#ffffff",
          borderRadius: 22,
          padding: 32,
          boxShadow: "0 16px 36px rgba(15,23,42,0.06)",
          border: "1px solid #e5e7eb",
        }}
      >
        <h3 style={{ fontSize: 22, fontWeight: 700, marginBottom: 20 }}>
          📊 Sistem Özeti
        </h3>

        <p style={{ fontSize: 15, marginBottom: 8 }}>
          📦 <strong>Toplam Kargo Adedi:</strong>{" "}
          {summary?.total_cargo_count ?? 0}
        </p>

        <p style={{ fontSize: 15 }}>
          ⚖️ <strong>Toplam Kargo Ağırlığı:</strong>{" "}
          {summary?.total_cargo_weight ?? 0} kg
        </p>
      </div>
    </>
  );
};

export default AdminDashboard;


