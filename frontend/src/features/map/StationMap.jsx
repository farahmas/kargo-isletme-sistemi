//frontend/src/features/map/StationMap.jsx

import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

const icon = new L.Icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

const StationMap = ({ stations }) => {
  return (
    <MapContainer
      center={[40.7667, 29.9167]} 
      zoom={10}
      style={{ height: "400px", width: "100%", borderRadius: "12px" }}
    >
      <TileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution="&copy; OpenStreetMap contributors"
      />

      {stations.map((s) => (
        <Marker
          key={s.id}
          position={[Number(s.latitude), Number(s.longitude)]}
          icon={icon}
        >
          <Popup>
            <strong>{s.name}</strong>
            <br />
            {s.latitude}, {s.longitude}
          </Popup>
        </Marker>
      ))}
    </MapContainer>
  );
};

export default StationMap;


