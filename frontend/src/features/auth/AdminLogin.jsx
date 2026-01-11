// frontend/src/features/auth/AdminLogin.jsx

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { login } from "../../services/auth.service";
import "./login.css";

const AdminLogin = () => {
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError(null);

    try {
      await login(username, password);
      navigate("/admin/dashboard");
    } catch (err) {
      console.error("Login hatası:", err);
      setError("Kullanıcı adı veya şifre hatalı");
    }
  };

  return (
    <div className="login-bg">
      <div className="overlay" />

      <div className="login-box glass">
        <h1>Yönetici Girişi</h1>
        <p>Yetkili personel girişi</p>

        <form onSubmit={handleLogin} className="login-form">
          <input
            type="text"
            placeholder="Kullanıcı adı"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
          />

          <input
            type="password"
            placeholder="Şifre"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />

          {error && (
            <p style={{ color: "red", marginTop: 8 }}>{error}</p>
          )}

          <button type="submit">Giriş Yap</button>
        </form>
      </div>
    </div>
  );
};

export default AdminLogin;

