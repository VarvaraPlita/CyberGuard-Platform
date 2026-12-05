import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import aiImage from "../assets/background.png";
import "./AuthPage.css";

export default function Register() {
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const response = await fetch("http://localhost:8000/auth/register", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ username, email, password }),
      });

      const data = await response.json();

      if (response.ok) {
        localStorage.setItem("username", username);
        navigate("/dashboard");
      } else {
        alert(data.detail || "Αποτυχία εγγραφής");
      }
    } catch (error) {
      console.error("Σφάλμα:", error);
      alert("Σφάλμα σύνδεσης με τον διακομιστή.");
    }
  };

  return (
    <div className="container">
      <div className="left-section" style={{ backgroundImage: `url(${aiImage})` }} />
      <div className="right-section">
        <form className="auth-box" onSubmit={handleSubmit}>
          <h2>Εγγραφή</h2>
          <input
            type="text"
            placeholder="Όνομα χρήστη"
            value={username}
            required
            onChange={(e) => setUsername(e.target.value)}
          />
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
          <button type="submit">Εγγραφή</button>
          <hr className="divider" />
          <div className="link">
            Έχεις ήδη λογαριασμό; <a href="/">Σύνδεση</a>
          </div>
        </form>
      </div>
    </div>
  );
}
