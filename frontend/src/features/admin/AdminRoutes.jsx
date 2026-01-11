import { useEffect, useState, useCallback } from "react";
import { getPlanningRuns } from "../../services/routes.service";
import RouteMap from "./components/RouteMap";

const formatDateTR = (dateStr) => {
  if (!dateStr) return "-";
  const [y, m, d] = dateStr.split("-");
  return `${d}.${m}.${y}`;
};

const objectiveMap = {
  MIN_COST: "Minimum Maliyet",
  MIN_COST_MAX_COUNT: "Min. Maliyet + Maks. Adet",
  MIN_COST_MAX_WEIGHT: "Min. Maliyet + Maks. Ağırlık",
};

const InfoCard = ({ icon, title, value }) => (
  <div
    style={{
      background: "#ffffff",
      borderRadius: 18,
      padding: 20,
      minWidth: 220,
      boxShadow: "0 12px 28px rgba(0,0,0,0.08)",
    }}
  >
    <p style={{ fontSize: 14, color: "#64748b", marginBottom: 6 }}>
      {icon} {title}
    </p>
    <h3 style={{ fontSize: 20, fontWeight: 700, color: "#0f172a" }}>
      {value}
    </h3>
  </div>
);

const AdminRoutes = () => {
  const [planDate, setPlanDate] = useState("");
  const [selectedScenario, setSelectedScenario] = useState("");
  const [mode, setMode] = useState("FIXED");
  const [objective, setObjective] = useState("MIN_COST");
  const [planning, setPlanning] = useState(false);

  const [mapVehicles, setMapVehicles] = useState([]);
  const [runs, setRuns] = useState([]);
  const [selectedRun, setSelectedRun] = useState(null);
  const [loading, setLoading] = useState(true);
  const [vehicles, setVehicles] = useState([]);

  const safeReadError = async (res) => {
    const t = await res.text();
    try {
      const j = JSON.parse(t);
      return j.detail || j.error || t;
    } catch {
      return t || "Bilinmeyen hata";
    }
  };

  const fetchRuns = useCallback(async () => {
    try {
      const data = await getPlanningRuns();
      const list = Array.isArray(data) ? data : [];
      setRuns(list);

      const active = list.find((r) => r.is_active);
      setSelectedRun(active || list[0] || null);
    } catch (e) {
      console.error("Seferler alınamadı", e);
      setRuns([]);
      setSelectedRun(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchRuns();
  }, [fetchRuns]);

  const loadScenarioData = async () => {
    console.log(`📦 ADIM 1: Senaryo ${selectedScenario} backend'e yükleniyor...`);

    const res = await fetch("http://127.0.0.1:8000/api/planning/load-scenario/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${localStorage.getItem("accessToken")}`,
      },
      body: JSON.stringify({
        scenario: selectedScenario,
        planned_date: planDate,
      }),
    });

    if (!res.ok) {
      const errMsg = await safeReadError(res);
      throw new Error("Senaryo yüklenemedi: " + errMsg);
    }

    const result = await res.json();
    console.log("✅ ADIM 1 BAŞARILI: Kargolar kaydedildi.", result);
    return result;
  };

  const runPlanning = async () => {
    if (!planDate) return alert("Lütfen planlama tarihi seçmelisin!");

    try {
      setPlanning(true);

      if (selectedScenario) {
        await loadScenarioData();
      } else {
        console.log("ℹ️ Senaryo seçilmedi, mevcut kargolar ile planlama yapılıyor...");
      }

      console.log("⚙️ ADIM 2: Rota algoritması çalışıyor...");

      const runResponse = await fetch("http://127.0.0.1:8000/api/planning/run/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${localStorage.getItem("accessToken")}`,
        },
        body: JSON.stringify({
          planned_date: planDate,
          mode,
          objective,
        }),
      });

      if (!runResponse.ok) {
        const errMsg = await safeReadError(runResponse);
        throw new Error("Planlama servisi hata verdi: " + errMsg);
      }

      const runResult = await runResponse.json();
      console.log("✅ ADIM 2 BAŞARILI: Planlama tamam.", runResult);

      await fetchRuns();
      
      const freshRuns = await getPlanningRuns();
      const newRun = Array.isArray(freshRuns) ? freshRuns.find(r => r.run_id === runResult.run_id) : null;
      if (newRun) {
        setSelectedRun(newRun);
        setMapVehicles([]);
      }

      alert("Başarılı! Planlama tamamlandı. 🚀");
    } catch (err) {
      console.error("❌ HATA:", err);
      alert("İşlem başarısız: " + err.message);
    } finally {
      setPlanning(false);
    }
  };

  // ✅ Seçilen run değişince araçları çek
  useEffect(() => {
    if (!selectedRun?.run_id) {
      setVehicles([]);
      return;
    }

    const fetchVehicles = async () => {
      try {
        console.log("✅ VEHICLE FETCH RUN ID:", selectedRun.run_id);
        const res = await fetch(
          `http://127.0.0.1:8000/api/planning/runs/${selectedRun.run_id}/vehicles/`,
          {
            headers: { Authorization: `Bearer ${localStorage.getItem("accessToken")}` },
          }
        );

        if (!res.ok) {
          const errMsg = await safeReadError(res);
          throw new Error("Araç API hata: " + errMsg);
        }

        const data = await res.json();
        setVehicles(data.vehicles || []);
      } catch (err) {
        console.error("❌ Araçlar alınamadı:", err);
        setVehicles([]);
      }
    };

    fetchVehicles();
  }, [selectedRun]);

  if (loading) return <p>Yükleniyor...</p>;

  // İstatistik hesaplama
  const stats = selectedRun ? [
    {
      id: "date",
      icon: "📅",
      title: "Planlama Tarihi",
      value: formatDateTR(selectedRun.planned_date),
    },
    {
      id: "objective",
      icon: "🎯",
      title: "Optimizasyon Amacı",
      value: objectiveMap[selectedRun.objective] || selectedRun.objective,
    },
    {
      id: "vehicle-count",
      icon: "🚚",
      title: "Araç Sayısı",
      value: vehicles.length,
    },
    {
      id: "total-cost",
      icon: "💰",
      title: "Toplam Maliyet",
      value: `${vehicles.reduce((sum, v) => sum + Number(v.total_cost || 0), 0).toFixed(2)} ₺`,
    },
  ] : [];

  return (
    <>
      <h1 style={{ fontSize: 32, fontWeight: 800, marginBottom: 20, color: "#0f172a" }}>
        🚛 Rota Planlama
      </h1>

      <div
        style={{
          background: "#ffffff",
          padding: 24,
          borderRadius: 20,
          boxShadow: "0 20px 40px rgba(15,23,42,0.08)",
          display: "flex",
          gap: 16,
          alignItems: "center",
          flexWrap: "wrap",
          marginBottom: 40,
          border: "1px solid #e5e7eb",
        }}
      >
        <select
          value={selectedScenario}
          onChange={(e) => setSelectedScenario(e.target.value)}
          style={{
            padding: "10px 14px",
            borderRadius: 10,
            border: "1px solid #e5e7eb",
            background: "#f1f5f9",
            fontSize: 14,
            color: "#0f172a",
            cursor: "pointer",
            fontWeight: "600",
          }}
        >
          <option value="">📦 Senaryo Seç (Opsiyonel)</option>
          <option value="SCENARIO_1">Senaryo 1 – 1425 kg / 113 kargo</option>
          <option value="SCENARIO_2">Senaryo 2 – 905 kg / 118 kargo</option>
          <option value="SCENARIO_3">Senaryo 3 – 2700 kg (Kiralık araç)</option>
          <option value="SCENARIO_4">Senaryo 4 – 1550 kg / araç sayısı optimizasyonu</option>
        </select>

        <input
          type="date"
          value={planDate}
          onChange={(e) => setPlanDate(e.target.value)}
          style={{
            padding: "10px 14px",
            borderRadius: 10,
            border: "1px solid #e5e7eb",
            background: "#f8fafc",
            fontSize: 14,
            color: "#0f172a",
          }}
        />

        <select
          value={mode}
          onChange={(e) => setMode(e.target.value)}
          style={{
            padding: "10px 14px",
            borderRadius: 10,
            border: "1px solid #e5e7eb",
            background: "#f8fafc",
            fontSize: 14,
            color: "#0f172a",
            cursor: "pointer",
          }}
        >
          <option value="FIXED">Belirli Sayıda Araç</option>
          <option value="UNLIMITED">Sınırsız Araç (Kiralama)</option>
        </select>

        <select
          value={objective}
          onChange={(e) => setObjective(e.target.value)}
          style={{
            padding: "10px 14px",
            borderRadius: 10,
            border: "1px solid #e5e7eb",
            background: "#f8fafc",
            fontSize: 14,
            color: "#0f172a",
            cursor: "pointer",
          }}
        >
          <option value="MIN_COST">Minimum Maliyet</option>
          <option value="MIN_COST_MAX_COUNT">Min. Maliyet + Maks. Adet</option>
          <option value="MIN_COST_MAX_WEIGHT">Min. Maliyet + Maks. Ağırlık</option>
        </select>

        <button
          onClick={runPlanning}
          disabled={planning}
          style={{
            padding: "10px 22px",
            borderRadius: 12,
            border: "none",
            background: "#16a34a",
            color: "#ffffff",
            fontWeight: 600,
            cursor: "pointer",
            boxShadow: "0 10px 20px rgba(22,163,74,0.35)",
          }}
        >
          {planning ? "Planlanıyor..." : "Planlamayı Çalıştır"}
        </button>
      </div>

      {runs.length === 0 ? (
        <div style={{ 
          marginTop: 20, 
          padding: 20, 
          background: "#fff7ed", 
          border: "1px solid #fdba74", 
          borderRadius: 12,
          color: "#9a3412"
        }}>
          ⚠️ <strong>Henüz oluşturulmuş bir sefer yok.</strong> 
          <p style={{marginTop: 8}}>Yukarıdaki formu kullanarak ilk planlamayı yapabilirsiniz.</p>
        </div>
      ) : (
        <>
          <select
            value={selectedRun?.run_id ?? ""}
            onChange={(e) => {
              const run = runs.find((r) => r.run_id === Number(e.target.value));
              setSelectedRun(run || null);
              setMapVehicles([]);
            }}
            style={{
              padding: "10px 14px",
              borderRadius: 12,
              marginBottom: 32,
              fontSize: 14,
              background: "#ffffff",
              border: "1px solid #e5e7eb",
              boxShadow: "0 6px 16px rgba(15,23,42,0.06)",
            }}
          >
            {runs.map((run) => (
              <option key={run.run_id} value={run.run_id}>
                {formatDateTR(run.planned_date)} – {objectiveMap[run.objective] || run.objective}
                {run.is_active ? " (Aktif)" : ""}
              </option>
            ))}
          </select>

          {selectedRun && (
            <div style={{ display: "flex", gap: 20, flexWrap: "wrap", marginBottom: 36 }}>
              {stats.map((stat) => (
                <InfoCard key={stat.id} icon={stat.icon} title={stat.title} value={stat.value} />
              ))}
            </div>
          )}

          {selectedRun && vehicles.length === 0 && (
            <div style={{
              background: "#fff7ed",
              border: "1px solid #fdba74",
              color: "#9a3412",
              padding: 20,
              borderRadius: 14,
              marginBottom: 32,
            }}>
              ⚠️ <strong>Rota Henüz Oluşturulmadı</strong>
              <p style={{ marginTop: 6 }}>Bu sefer için araçlara henüz durak ve güzergâh ataması yapılmamıştır.</p>
            </div>
          )}

          {vehicles.length > 0 && (
            <div style={{
              background: "#ffffff",
              borderRadius: 18,
              padding: 24,
              marginBottom: 40,
              boxShadow: "0 12px 28px rgba(0,0,0,0.08)",
            }}>
              <h3 style={{ fontSize: 22, fontWeight: 700, marginBottom: 16 }}>📊 Araç Bazlı Rota Özeti</h3>
              <table className="table" style={{ width: "100%", borderCollapse: "collapse" }}>
                <thead>
                  <tr style={{ textAlign: "left", borderBottom: "2px solid #f1f5f9" }}>
                    <th style={{ padding: 12 }}>Araç</th>
                    <th style={{ padding: 12 }}>Tip</th>
                    <th style={{ padding: 12 }}>Kapasite (kg)</th>
                    <th style={{ padding: 12 }}>Kullanılan (kg)</th>
                    <th style={{ padding: 12 }}>Mesafe (km)</th>
                    <th style={{ padding: 12 }}>Maliyet (₺)</th>
                  </tr>
                </thead>
                <tbody>
                  {vehicles.map((v) => (
                    <tr key={v.vehicle_id} style={{ borderBottom: "1px solid #f1f5f9" }}>
                      <td style={{ padding: 12 }}>Araç {v.vehicle_no}</td>
                      <td style={{ padding: 12 }}>
                        <span style={{
                          background: v.is_rented ? "#fff7ed" : "#f0fdf4",
                          color: v.is_rented ? "#c2410c" : "#15803d",
                          padding: "4px 8px", borderRadius: 6, fontSize: 12, fontWeight: 600
                        }}>
                          {v.is_rented ? "Kiralık" : "Firma"}
                        </span>
                      </td>
                      <td style={{ padding: 12 }}>{v.capacity_kg}</td>
                      <td style={{ padding: 12 }}>{v.used_weight_kg}</td>
                      <td style={{ padding: 12 }}>{Number(v.total_km || 0).toFixed(2)}</td>
                      <td style={{ padding: 12 }}>{Number(v.total_cost || 0).toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <div style={{ marginTop: 16, textAlign: "right", fontWeight: 700, fontSize: 18 }}>
                Toplam Maliyet: {vehicles.reduce((sum, v) => sum + Number(v.total_cost || 0), 0).toFixed(2)} ₺
              </div>
            </div>
          )}

          <div style={{ display: "flex", gap: 20, flexWrap: "wrap" }}>
            {vehicles.map((vehicle) => {
              const usagePercent = Math.round((Number(vehicle.used_weight_kg) / Number(vehicle.capacity_kg)) * 100);
              return (
                <div key={vehicle.vehicle_id} style={{
                  width: 320, background: "#ffffff", borderRadius: 18, padding: 20, boxShadow: "0 12px 28px rgba(0,0,0,0.08)",
                }}>
                  <h3>🚚 Araç {vehicle.vehicle_no}</h3>
                  <p>{vehicle.is_rented ? "🟡 Kiralık Araç" : "🟢 Firma Aracı"}</p>
                  <p>Kapasite: {vehicle.capacity_kg} kg</p>
                  <p>Kullanılan: {vehicle.used_weight_kg} kg</p>
                  <div style={{ margin: "10px 0" }}>
                    <div style={{ height: 8, background: "#e5e7eb", borderRadius: 8 }}>
                      <div style={{
                        width: `${usagePercent}%`, height: "100%", borderRadius: 8,
                        background: usagePercent > 80 ? "#dc2626" : "#16a34a",
                      }} />
                    </div>
                    <small>%{usagePercent} kapasite kullanımı</small>
                  </div>
                  <p>Mesafe: {vehicle.total_km} km</p>
                  <p>Maliyet: {vehicle.total_cost} ₺</p>
                  <button style={{
                    marginTop: 14, width: "100%", padding: "10px", borderRadius: 10, border: "none",
                    background: "#2563eb", color: "#fff", cursor: "pointer",
                  }} onClick={() => setMapVehicles([...vehicles])}>
                    Haritada Göster
                  </button>
                </div>
              );
            })}
          </div>

          {mapVehicles.length > 0 && (
            <div style={{ marginTop: 50 }}>
              <h2 style={{ fontSize: 24, fontWeight: 700, color: "#0f172a" }}>🗺️ Rota Haritası</h2>
              <RouteMap vehicles={mapVehicles} />
            </div>
          )}
        </>
      )}
    </>
  );
};

export default AdminRoutes;