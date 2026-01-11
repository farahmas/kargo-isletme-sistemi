// src/features/auth/LoginLanding.jsx

import { useNavigate } from "react-router-dom";
import "./login.css";

const LoginLanding = () => {
  const navigate = useNavigate();

  return (
    <div className="login-bg">
      <div className="overlay" />

      <div className="login-box">
        <h1>Kargo İşletme Sistemi</h1>
        <p>Yük ve rota planlama yönetim platformu</p>

        <div className="login-buttons">
          <button onClick={() => navigate("/login/admin")}>
            Yönetici Girişi
          </button>

          <button onClick={() => navigate("/login/user")}>
            Kullanıcı Girişi
          </button>
        </div>
      </div>
    </div>
  );
};

export default LoginLanding;



