// frontend/src/features/auth/UserLogin.jsx

import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import apiClient from "../../services/apiClient";
import "./login.css";

const UserLogin = () => {
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      const res = await apiClient.post("/auth/token/", {
        username,
        password,
      });

      localStorage.setItem("accessToken", res.data.access);
      localStorage.setItem("refreshToken", res.data.refresh);

      navigate("/user/dashboard");
    } catch (err) {
      setError("Kullanıcı adı veya şifre hatalı");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-bg">
      <div className="overlay" />

      <div className="login-box">
        <h1>Kullanıcı Girişi</h1>
        <p>Kargo gönderimi için giriş yapın</p>

        <form onSubmit={handleLogin} className="login-form">
          <input
            type="text"
            placeholder="Kullanıcı adı"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
          />

          <input
            type="password"
            placeholder="Şifre"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />

          {error && <p className="error-text">{error}</p>}

          <button type="submit" disabled={loading}>
            {loading ? "Giriş yapılıyor..." : "Giriş Yap"}
          </button>
        </form>

        
        <p style={{ marginTop: 16, textAlign: "center", color: "#ccc" }}>
          Hesabın yok mu?{" "}
          <Link
            to="/register/user"
            style={{
              color: "#3b82f6",
              fontWeight: 500,
              textDecoration: "none",
            }}
          >
            Kayıt Ol
          </Link>
        </p>
      </div>
    </div>
  );
};

export default UserLogin;


