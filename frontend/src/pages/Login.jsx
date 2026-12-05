import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import aiImage from "../assets/background.png";
import "./AuthPage.css";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const response = await fetch("http://localhost:8000/auth/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ email, password }),
      });

      const data = await response.json();

      if (response.ok) {
        const username = data.message.replace("Welcome ", "");
        localStorage.setItem("username", username);
        navigate("/dashboard");
      } else {
        alert(data.detail || "Σφάλμα σύνδεσης");
      }
    } catch (error) {
      console.error("Σφάλμα:", error);
      alert("Αποτυχία σύνδεσης με τον διακομιστή.");
    }
  };

  return (
    <div className="container">
      <div className="left-section" style={{ backgroundImage: `url(${aiImage})` }} />
      <div className="right-section">
        <form className="auth-box" onSubmit={handleSubmit}>
          <h2>Σύνδεση</h2>
          <input
            type="email"
            placeholder="Email"
            value={email}
            required
            onChange={(e) => setEmail(e.target.value)}
          />
          <input
            type="password"
            placeholder="Κωδικός"
            value={password}
            required
            onChange={(e) => setPassword(e.target.value)}
          />
          <button type="submit">Σύνδεση</button>
          <hr className="divider" />
          <div className="link">
            Δεν έχεις λογαριασμό; <a href="/register">Εγγραφή</a>
          </div>
        </form>
      </div>
    </div>
  );
}
