
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ShieldCheck, Lock, User, Eye, EyeOff } from "lucide-react";
import api from "../api";
import "./Login.css";

function Login() {
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const formData = new URLSearchParams();
      formData.append("username", username);
      formData.append("password", password);

      const response = await api.post("/api/auth/login", formData, {
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
      });

      sessionStorage.setItem("aegis_token", response.data.access_token);

      const userResponse = await api.get("/api/auth/me");
      sessionStorage.setItem(
        "aegis_user",
        JSON.stringify(userResponse.data)
      );

      navigate("/dashboard");
    } catch (err) {
      sessionStorage.removeItem("aegis_token");
      setError(
        err.response?.data?.detail || "Login failed. Check your credentials."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-card">
        <div className="login-logo">
          <ShieldCheck size={35} />
        </div>

        <h1>AEGIS-X</h1>
        <p className="login-subtitle">
          Cyber Threat Detection & Response Platform
        </p>

        <h2>Welcome Back</h2>
        <p className="login-description">
          Sign in to access your security dashboard.
        </p>

        <form onSubmit={handleLogin}>
          <label>Username</label>
          <div className="login-input">
            <User size={18} />
            <input
              type="text"
              placeholder="Enter username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>

          <label>Password</label>
          <div className="login-input">
            <Lock size={18} />
            <input
              type={showPassword ? "text" : "password"}
              placeholder="Enter password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
            <button
              type="button"
              className="password-toggle"
              onClick={() => setShowPassword(!showPassword)}
            >
              {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>

          {error && <p className="login-error">{error}</p>}

          <button className="login-submit" type="submit" disabled={loading}>
            {loading ? "Authenticating..." : "Sign In"}
          </button>
        </form>

        <div className="login-footer">
          <ShieldCheck size={15} />
          Secure Administrator Access
        </div>
      </div>
    </div>
  );
}

export default Login;
