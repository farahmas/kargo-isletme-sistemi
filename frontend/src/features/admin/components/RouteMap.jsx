import { MapContainer, TileLayer, Polyline, Marker, Popup } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import L from "leaflet";

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  iconUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
});


const COLORS = [
  "#2563eb",
  "#dc2626",
  "#16a34a",
  "#9333ea",
  "#ea580c",
  "#0d9488",
];


const createNumberIcon = (number, color) =>
  L.divIcon({
    className: "",
    html: `
      <div style="
        background:${color};
        color:#fff;
        width:28px;
        height:28px;
        border-radius:50%;
        display:flex;
        align-items:center;
        justify-content:center;
        font-weight:700;
        border:2px solid white;
        box-shadow:0 2px 6px rgba(0,0,0,0.3);
      ">
        ${number}
      </div>
    `,
    iconSize: [28, 28],
    iconAnchor: [14, 28],
  });

const startIcon = L.divIcon({
  html: "🚚",
  iconSize: [28, 28],
  iconAnchor: [14, 28],
});

const endIcon = L.divIcon({
  html: "🏁",
  iconSize: [28, 28],
  iconAnchor: [14, 28],
});


const RouteMap = ({ vehicles }) => {
  if (!vehicles || vehicles.length === 0) return null;

  const center = [40.8236, 29.9213]; 

  return (
    <div style={{ width: "100%", height: 500 }}>
      <MapContainer center={center} zoom={11} style={{ height: "100%" }}>
        <TileLayer
          attribution="&copy; OpenStreetMap contributors"
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {vehicles.map((vehicle, vIdx) => {
          const color = COLORS[vIdx % COLORS.length];

          
          const uniqueStops = [];
          const seen = new Set();

          (vehicle.stops || []).forEach((s) => {
            const key = `${s.latitude}-${s.longitude}-${s.station_name}`;
            if (!seen.has(key)) {
              seen.add(key);
              uniqueStops.push(s);
            }
          });

          return (
            <div key={vehicle.vehicle_id ?? vehicle.id}>
              {/* 🔴 DURAKLAR */}
              {uniqueStops.map((stop, idx) => {
                const isFirst = idx === 0;
                const isLast = idx === uniqueStops.length - 1;

                let icon = createNumberIcon(idx + 1, color);
                if (isFirst) icon = startIcon;
                if (isLast) icon = endIcon;

                return (
                  <Marker
                    key={`${vehicle.id}-${idx}`}
                    position={[stop.latitude, stop.longitude]}
                    icon={icon}
                  >
                    <Popup>
                      <strong>{stop.station_name}</strong>
                      <br />
                      Araç #{vehicle.vehicle_no}
                      <br />
                      Durak: {idx + 1}
                    </Popup>
                  </Marker>
                );
              })}

              
              {vehicle.segments?.map((seg) => (
                <Polyline
                  key={seg.id}
                  positions={seg.polyline_geojson.coordinates.map(
                    ([lon, lat]) => [lat, lon]
                  )}
                  pathOptions={{
                    color,
                    weight: 5,
                    opacity: 0.85,
                  }}
                />
              ))}
            </div>
          );
        })}
      </MapContainer>
    </div>
  );
};

export default RouteMap;


