import { useEffect, useState } from "react";
import apiClient from "../../services/apiClient";
import StationMap from "../map/StationMap";

const AdminStations = () => {
  const [stations, setStations] = useState([]);
  const [name, setName] = useState("");
  const [lat, setLat] = useState("");
  const [lon, setLon] = useState("");

  const fetchStations = async () => {
    const res = await apiClient.get("/stations/");
    setStations(res.data);
  };

  useEffect(() => {
    fetchStations();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!name || !lat || !lon) {
      alert("Tüm alanları doldurmalısın");
      return;
    }

    try {
      await apiClient.post("/stations/", {
        name,
        latitude: lat,
        longitude: lon,
        is_active: true,
      });

      setName("");
      setLat("");
      setLon("");
      fetchStations();
    } catch {
      alert("İstasyon eklenirken hata oluştu");
    }
  };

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
        📍 İstasyon Yönetimi
      </h1>

      
      <div
        style={{
          background: "#ffffff",
          borderRadius: 20,
          padding: 24,
          boxShadow: "0 16px 36px rgba(15,23,42,0.08)",
          marginBottom: 32,
          border: "1px solid #e5e7eb",
        }}
      >
        <h3
          style={{
            fontSize: 18,
            fontWeight: 700,
            color: "#0f172a",
            marginBottom: 16,
          }}
        >
          ➕ Yeni İstasyon Ekle
        </h3>

        <form
          onSubmit={handleSubmit}
          style={{
            display: "flex",
            gap: 12,
            flexWrap: "wrap",
          }}
        >
          <input
            placeholder="İstasyon Adı"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
            style={inputStyle}
          />
          <input
            placeholder="Enlem (Latitude)"
            value={lat}
            onChange={(e) => setLat(e.target.value)}
            required
            style={inputStyle}
          />
          <input
            placeholder="Boylam (Longitude)"
            value={lon}
            onChange={(e) => setLon(e.target.value)}
            required
            style={inputStyle}
          />

          <button
            type="submit"
            style={{
              padding: "10px 20px",
              borderRadius: 12,
              border: "none",
              background: "#2563eb",
              color: "#ffffff",
              fontWeight: 600,
              cursor: "pointer",
              boxShadow: "0 8px 18px rgba(37,99,235,0.35)",
            }}
          >
            Ekle
          </button>
        </form>
      </div>

      
      <div
        style={{
          background: "#ffffff",
          borderRadius: 20,
          padding: 24,
          boxShadow: "0 16px 36px rgba(15,23,42,0.08)",
          border: "1px solid #e5e7eb",
        }}
      >
        <h3
          style={{
            fontSize: 18,
            fontWeight: 700,
            color: "#0f172a",
            marginBottom: 16,
          }}
        >
          🗺️ İstasyonlar Haritası
        </h3>

        <StationMap stations={stations} />
      </div>
    </>
  );
};


const inputStyle = {
  padding: "10px 14px",
  borderRadius: 10,
  border: "1px solid #e5e7eb",
  background: "#f8fafc",
  fontSize: 14,
  color: "#0f172a",
};

export default AdminStations;


