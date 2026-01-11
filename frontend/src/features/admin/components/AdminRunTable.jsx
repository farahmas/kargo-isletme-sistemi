import { useEffect, useState } from "react";
import apiClient from "../../services/apiClient";

const AdminRunTable = ({ runId }) => {
  const [vehicles, setVehicles] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!runId) return;

    const fetchVehicles = async () => {
      try {
        setLoading(true);
        const res = await apiClient.get(
          `/planning/runs/${runId}/vehicles/`
        );
        setVehicles(res.data.vehicles || []);
      } catch (err) {
        console.error("Araçlar alınamadı", err);
        setVehicles([]);
      } finally {
        setLoading(false);
      }
    };

    fetchVehicles();
  }, [runId]);

  const toplamMaliyet = vehicles.reduce(
    (sum, v) => sum + Number(v.total_cost || 0),
    0
  );

  if (!runId) return <p>Sefer seçiniz</p>;
  if (loading) return <p>Yükleniyor...</p>;

  return (
    <div className="card">
      <h2>🚚 Sefer Araç Özeti</h2>

      <table className="table">
        <thead>
          <tr>
            <th>Araç</th>
            <th>Kapasite (kg)</th>
            <th>Yük (kg)</th>
            <th>Mesafe (km)</th>
            <th>Maliyet</th>
          </tr>
        </thead>
        <tbody>
          {vehicles.map((v) => (
            <tr key={v.vehicle_id}>
              <td>Araç #{v.vehicle_no}</td>
              <td>{v.capacity_kg}</td>
              <td>{v.used_weight_kg}</td>
              <td>{v.total_km}</td>
              <td>{v.total_cost}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <h3 style={{ marginTop: 16 }}>
        💰 Toplam Maliyet: {toplamMaliyet.toFixed(2)}
      </h3>
    </div>
  );
};

export default AdminRunTable;


