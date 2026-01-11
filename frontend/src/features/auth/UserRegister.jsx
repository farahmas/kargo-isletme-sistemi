import { useState } from "react";
import { useNavigate } from "react-router-dom";
import apiClient from "../../services/apiClient";
import "./login.css";

const UserRegister = () => {
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleRegister = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      await apiClient.post("/auth/register/", {
        username,
        password,
      });

      
      navigate("/login/user");
    } catch (err) {
      setError("Kayıt oluşturulamadı (kullanıcı adı alınmış olabilir)");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-bg">
      <div className="overlay" />

      <div className="login-box">
        <h1>Kayıt Ol</h1>
        <p>Kargo gönderimi için hesap oluştur</p>

        <form onSubmit={handleRegister} className="login-form">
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
            {loading ? "Kayıt yapılıyor..." : "Kayıt Ol"}
          </button>
        </form>

        
        <p style={{ marginTop: 16, textAlign: "center", color: "#ccc" }}>
          Zaten hesabın var mı?{" "}
          <span
            style={{ color: "#3b82f6", cursor: "pointer", fontWeight: 500 }}
            onClick={() => navigate("/login/user")}
          >
            Giriş Yap
          </span>
        </p>
      </div>
    </div>
  );
};

export default UserRegister;



