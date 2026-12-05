import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";

export default function PhishingChecker() {
  const navigate = useNavigate();
  const username = localStorage.getItem("username");
  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [result, setResult] = useState(null);

  useEffect(() => {
    if (!username) {
      navigate("/login");
    }
  }, [username, navigate]);

  const handleLogout = () => {
    localStorage.removeItem("username");
    navigate("/");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    try {
      const response = await axios.post("http://127.0.0.1:8000/phishing/predict", {
        subject,
        body,
      });

      console.log("RESPONSE DATA:", response.data);

      // Περιμένουμε object τύπου:
      // { prediction: "...", probability: 0.1234 }
      if (
        response?.data &&
        typeof response.data === "object" &&
        "prediction" in response.data &&
        "probability" in response.data
      ) {
        setResult(response.data);
      } else {
        setResult({
          prediction: "Χωρίς πρόβλεψη",
          probability: 0,
        });
      }
    } catch (error) {
      console.error("Error during analysis:", error?.response?.data || error);

      setResult({
        prediction: "Σφάλμα κατά την ανάλυση",
        probability: 0,
      });
    }
  };

  return (
    <>
      <style>
        {`
          * { box-sizing: border-box; }

          body, html, #root {
            margin: 0;
            padding: 0;
            font-family: 'Inter', sans-serif;
            height: 100%;
            background-color: #f5f5fa;
          }

          .dashboard-container {
            display: flex;
            height: 100vh;
            background-color: #f5f5fa;
            color: #1e1b4b;
          }

          .sidebar {
            width: 240px;
            background-color: #1e1b4b;
            display: flex;
            flex-direction: column;
            padding: 20px;
          }

          .sidebar h2 {
            color: #a78bfa;
            margin-bottom: 30px;
          }

          .sidebar a {
            color: #e0e0e0;
            text-decoration: none;
            margin-bottom: 16px;
            font-size: 15px;
            transition: color 0.2s ease;
          }

          .sidebar a:hover {
            color: #c7bfff;
          }

          .main-content {
            flex: 1;
            display: flex;
            flex-direction: column;
          }

          .topbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 16px 32px;
            background-color: #ffffff;
            box-shadow: 0px 2px 6px rgba(0, 0, 0, 0.05);
          }

          .topbar .logo {
            font-weight: 600;
            font-size: 18px;
            color: #1e1b4b;
          }

          .topbar .user {
            font-size: 15px;
            color: #1e1b4b;
          }

          .logout-button {
            background: #ef4444;
            border: none;
            color: white;
            padding: 8px 14px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 13px;
            margin-left: 16px;
            transition: background 0.3s;
          }

          .logout-button:hover {
            background: #dc2626;
          }

          .checker-section {
            padding: 32px;
          }

          .form-container {
            background: white;
            padding: 32px;
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
            max-width: 600px;
            margin: 0 auto;
          }

          .sidebar h2 {
            color: #a78bfa;
            margin-bottom: 30px;
          }

          .form-container input,
          .form-container textarea {
            width: 100%;
            padding: 12px 14px;
            margin-bottom: 16px;
            border-radius: 8px;
            border: 1px solid #ccc;
            font-size: 14px;
            resize: vertical;
          }

          .form-container button {
            width: 100%;
            padding: 12px;
            background: #7c3aed;
            color: white;
            font-weight: 600;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            transition: background 0.3s;
          }

          .form-container button:hover {
            background: #6b21a8;
          }

          .result {
            margin-top: 20px;
            font-size: 15px;
            color: #1e1b4b;
            background-color: #f4f4fc;
            padding: 12px 16px;
            border-radius: 8px;
            border-left: 4px solid #7c3aed;
          }
        `}
      </style>

      <div className="dashboard-container">
        <aside className="sidebar">
          <h2>CyberGuard</h2>
          <a href="/dashboard">Αρχική</a>
          <a href="/phishing-checker">Phishing Email Checker</a>
          <a href="/breached-checker">Email Breach Checker</a>
          <a href="/url-sandbox">URL Sandbox</a>
          <a href="/threat-analyzer">Threat Analyzer</a>
          <a href="/settings">Ρυθμίσεις</a>
        </aside>

        <main className="main-content">
          <div className="topbar">
            <div className="logo">Phishing Checker</div>
            <div className="user">
              Καλωσήρθες, <strong>{username}</strong>
              <button className="logout-button" onClick={handleLogout}>Αποσύνδεση</button>
            </div>
          </div>

          <div className="checker-section">
            <div className="form-container">
              <h2>Έλεγχος Email για Phishing</h2>
              <form onSubmit={handleSubmit}>
                <input
                  type="text"
                  placeholder="Θέμα Email"
                  value={subject}
                  onChange={(e) => setSubject(e.target.value)}
                  required
                />
                <textarea
                  rows="6"
                  placeholder="Κείμενο Email"
                  value={body}
                  onChange={(e) => setBody(e.target.value)}
                  required
                />
                <button type="submit">Ανάλυση</button>
              </form>

              {result && (
                <div className="result">
                  Αποτέλεσμα: <strong>{result.prediction}</strong><br />
                  Πιθανότητα: <strong>{(Number(result.probability || 0) * 100).toFixed(2)}%</strong>
                </div>
              )}
            </div>
          </div>
        </main>
      </div>
    </>
  );
}