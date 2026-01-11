import "leaflet/dist/leaflet.css";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import ProtectedRoute from "./features/auth/ProtectedRoute";
import UserRegister from "./features/auth/UserRegister";


import LoginLanding from "./features/auth/LoginLanding";
import AdminLogin from "./features/auth/AdminLogin";
import UserLogin from "./features/auth/UserLogin";



import AdminLayout from "./layouts/AdminLayout";
import AdminDashboard from "./features/admin/AdminDashboard";
import AdminRoutes from "./features/admin/AdminRoutes";
import AdminStations from "./features/admin/AdminStations";

import UserDashboard from "./features/user/UserDashboard";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        
        <Route path="/" element={<LoginLanding />} />
        <Route path="/login/user" element={<UserLogin />} />

        
        <Route path="/register/user" element={<UserRegister />} />
        <Route path="/login/admin" element={<AdminLogin />} />
        
        


        
        <Route
          path="/user/dashboard"
          element={
            <ProtectedRoute>
              <UserDashboard />
            </ProtectedRoute>
          }
        />

        
        <Route
          path="/admin"
          element={
            <ProtectedRoute>
              <AdminLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Navigate to="dashboard" />} />
          <Route path="dashboard" element={<AdminDashboard />} />
          <Route path="routes" element={<AdminRoutes />} />
          <Route path="stations" element={<AdminStations />} />
        </Route>

        
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;


