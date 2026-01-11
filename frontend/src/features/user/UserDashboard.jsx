import { useEffect, useState, useCallback } from "react";
import apiClient from "../../services/apiClient";
import StationMap from "../map/StationMap";
import RouteMap from "../admin/components/RouteMap";
import "./userDashboard.css";

const STATUS_LABELS = {
  PENDING: "Askıda",
  PLANNED: "Planlandı",
  REJECTED: "Reddedildi",
  CANCELLED: "İptal Edildi",
};

const UserDashboard = () => {
  const [stations, setStations] = useState([]);
  
  const [stationId, setStationId] = useState("");
  const [weight, setWeight] = useState("");
  
  const [scenarioId, setScenarioId] = useState("");
  const [scenarioDate, setScenarioDate] = useState("");
  const [scenarioLoading, setScenarioLoading] = useState(false);

  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState(null);

  const [myShipments, setMyShipments] = useState([]);
  const [myVehicles, setMyVehicles] = useState([]);

  const [routeDate, setRouteDate] = useState("");
  const [myRoutes, setMyRoutes] = useState([]);
  const [routeError, setRouteError] = useState(null);

  useEffect(() => {
    apiClient
      .get("/stations/")
      .then((res) => setStations(res.data))
      .catch(() => setStations([]));
  }, []);

  const fetchShipments = useCallback(async () => {
    try {
      const res = await apiClient.get("/cargo-requests/");
      setMyShipments(res.data);
    } catch {
      setMyShipments([]);
    }
  }, []);

  useEffect(() => {
    fetchShipments();
  }, [fetchShipments]);

  const fetchMyVehicles = useCallback(async () => {
    try {
      const res = await apiClient.get("/cargo-requests/my-vehicle/");
      const vehicles = Array.isArray(res.data)
        ? res.data
        : res.data
        ? [res.data]
        : [];

      const uniqueVehicles = Array.from(
        new Map(
          vehicles.map((v) => [
            `${v.assigned_vehicle_id}-${v.assigned_run_id}`,
            v,
          ])
        ).values()
      );

      setMyVehicles(uniqueVehicles);
    } catch {
      setMyVehicles([]);
    }
  }, []);

  useEffect(() => {
    fetchMyVehicles();
  }, [fetchMyVehicles]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage(null);

    if (!stationId || !weight || Number(weight) <= 0) {
      setMessage({ type: "error", text: "Lütfen geçerli bilgiler girin." });
      return;
    }

    try {
      setLoading(true);

      await apiClient.post("/cargo-requests/", {
        station: Number(stationId),
        cargo_count: 1,
        total_weight_kg: Number(weight),
      });

      setMessage({ type: "success", text: "✅ Kargonuz başarıyla alındı." });
      setStationId("");
      setWeight("");

      await fetchShipments();
      await fetchMyVehicles();
    } catch {
      setMessage({ type: "error", text: "❌ Kargo gönderilirken hata oluştu." });
    } finally {
      setLoading(false);
    }
  };

  const handleScenarioSubmit = async (e) => {
    e.preventDefault();
    setMessage(null);

    if (!scenarioId || !scenarioDate) {
      setMessage({ type: "error", text: "Lütfen senaryo ve tarih seçin." });
      return;
    }

    try {
      setScenarioLoading(true);
      
      await apiClient.post("/cargo-requests/load-scenario/", {
        scenario: scenarioId,
        planned_date: scenarioDate,
      });



      setMessage({ type: "success", text: `✅ Senaryo ${scenarioId} verileri yüklendi!` });
      
      await fetchShipments();
      await fetchMyVehicles();
      
    } catch (error) {
      console.error(error);
      setMessage({ type: "error", text: "❌ Senaryo yüklenirken hata oluştu." });
    } finally {
      setScenarioLoading(false);
    }
  };

  const cancelCargo = async (id) => {
    if (!window.confirm("Bu kargoyu iptal etmek istiyor musunuz?")) return;

    try {
      await apiClient.post(`/cargo-requests/${id}/cancel/`);
      await fetchShipments();
      await fetchMyVehicles();
    } catch {
      alert("Kargo iptal edilemedi.");
    }
  };

  const fetchMyRoute = async () => {
    if (!routeDate) {
      setRouteError("Lütfen tarih seçin.");
      return;
    }

    try {
      setRouteError(null);
      const res = await apiClient.get("/planning/my-route/", {
        params: { date: routeDate },
      });
      setMyRoutes(res.data.routes || []);
    } catch {
      setMyRoutes([]);
      setRouteError("Bu tarih için rota bulunamadı.");
    }
  };

  return (
    <div className="user-dashboard">
      <h1>👤 Kullanıcı Paneli</h1>
      <p className="subtitle">Kargo gönderimi ve rota takibi</p>

      {message && (
          <div className={`card`} style={{ padding: "15px", marginBottom: "20px", textAlign: "center", background: message.type === "error" ? "#fee2e2" : "#dcfce7", color: message.type === "error" ? "#991b1b" : "#166534" }}>
            <strong>{message.text}</strong>
          </div>
      )}

      <div className="card">
        <h2>📦 Tekli Kargo Gönder</h2>
        <form onSubmit={handleSubmit} className="form">
          <select
            value={stationId}
            onChange={(e) => setStationId(e.target.value)}
            required
            className="modern-select"
          >
            <option value="">İstasyon Seçiniz</option>
            {stations.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>

          <input
            type="number"
            placeholder="Toplam Ağırlık (kg)"
            value={weight}
            onChange={(e) => setWeight(e.target.value)}
            min="1"
            required
          />

          <button type="submit" disabled={loading}>
            {loading ? "Gönderiliyor..." : "Gönder"}
          </button>
        </form>
      </div>

      <div className="card" style={{ borderLeft: "5px solid #3b82f6" }}>
        <h2>🧪 Hazır Senaryo Yükle (Test)</h2>
        <p style={{ fontSize: "14px", color: "#64748b", marginBottom: "15px" }}>
          Tek tek girmek yerine, hazır test verilerini topluca yükleyebilirsiniz.
        </p>

        <form onSubmit={handleScenarioSubmit} className="form">
          <select
            value={scenarioId}
            onChange={(e) => setScenarioId(e.target.value)}
            required
            className="modern-select"
          >
            <option value="">Senaryo Seçiniz</option>
            <option value="SCENARIO_1">Senaryo 1 (Karışık - 1425kg)</option>
            <option value="SCENARIO_2">Senaryo 2 (Az Yoğun - 905kg)</option>
            <option value="SCENARIO_3">Senaryo 3 (Yüksek Ağırlık - 2700kg)</option>
            <option value="SCENARIO_4">Senaryo 4 (Dengeli - 1550kg)</option>
          </select>

          <input
            type="date"
            value={scenarioDate}
            onChange={(e) => setScenarioDate(e.target.value)}
            required
            placeholder="Planlanacak Tarih"
          />

          <button 
            type="submit" 
            disabled={scenarioLoading}
            style={{ backgroundColor: "#3b82f6" }} 
          >
            {scenarioLoading ? "Yükleniyor..." : "🚀 Senaryoyu Yükle"}
          </button>
        </form>
      </div>

      <div className="card">
        <h2>📄 Kargo Geçmişim</h2>

        {myShipments.length === 0 ? (
          <p>Henüz bir kargo göndermediniz.</p>
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>İstasyon</th>
                <th>Ağırlık</th>
                <th>Tarih</th>
                <th>Durum</th>
                <th>İşlem</th>
              </tr>
            </thead>
            <tbody>
              {myShipments.map((c) => (
                <tr key={c.id}>
                  <td>{c.station_name}</td>
                  <td>{c.total_weight_kg} kg</td>
                  <td>{c.requested_date}</td>
                  <td>{STATUS_LABELS[c.status] || c.status}</td>
                  <td>
                    {c.status === "PENDING" ? (
                      <button
                        className="cancel-btn"
                        onClick={() => cancelCargo(c.id)}
                      >
                        ❌ İptal Et
                      </button>
                    ) : (
                      "—"
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <div className="card">
        <h2>🚚 Atanan Araçlar</h2>

        {myVehicles.length === 0 ? (
          <p className="muted-text">Henüz araç atanmadı.</p>
        ) : (
          <div className="vehicle-list">
            {myVehicles.map((v) => (
              <div
                key={`${v.assigned_vehicle_id}-${v.assigned_run_id}`}
                className="vehicle-item"
              >
                <strong>🚛 Araç #{v.assigned_vehicle_id}</strong>
                <div>Sefer ID: {v.assigned_run_id}</div>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="card">
        <h2>🗺️ Benim Rotam</h2>

        <div className="route-controls">
          <div className="date-wrapper">
            <span className="icon">📅</span>
            <input
              type="date"
              value={routeDate}
              onChange={(e) => setRouteDate(e.target.value)}
            />
          </div>

          <button className="primary-btn" onClick={fetchMyRoute}>
            🗺️ Rotamı Göster
          </button>
        </div>

        {routeError && <p style={{ color: "#dc2626" }}>{routeError}</p>}
        {myRoutes.length > 0 && <RouteMap vehicles={myRoutes} />}
      </div>

      <div className="card">
        <h2>🗺️ Istasyonlar</h2>
        <StationMap stations={stations} />
      </div>
    </div>
  );
};

export default UserDashboard;