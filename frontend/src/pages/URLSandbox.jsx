import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";

export default function URLSandbox() {
  const [url, setUrl] = useState("");
  const [result, setResult] = useState(null);
  const [features, setFeatures] = useState(null);
  const [probability, setProbability] = useState(null);
  const [csvFile, setCsvFile] = useState(null);
  const [csvResults, setCsvResults] = useState([]);
  const [error, setError] = useState("");

  const navigate = useNavigate();
  const username = localStorage.getItem("username");

  useEffect(() => {
    if (!username) navigate("/login");
  }, [username, navigate]);

  const handleLogout = () => {
    localStorage.removeItem("username");
    navigate("/");
  };

  const handleUrlAnalysis = async () => {
    const cleanUrl = (url || "").trim();

    if (!cleanUrl) {
      setError("⚠️ Βάλε URL πρώτα.");
      return;
    }

    try {
      setError("");
      setResult(null);
      setProbability(null);
      setFeatures(null);

      const response = await axios.post(
        "http://127.0.0.1:8000/url-sandbox/analyze",
        { url: cleanUrl },
        { headers: { "Content-Type": "application/json" } }
      );

      const data = response.data;

      setResult(data?.neural_analysis?.prediction || null);
      setProbability(
        typeof data?.neural_analysis?.probability === "number"
          ? data.neural_analysis.probability
          : null
      );
      setFeatures(data?.sandbox_result?.features || null);
    } catch (err) {
      console.error(err?.response?.data || err);
      setError(err?.response?.data?.detail || "⚠️ Αποτυχία σύνδεσης με τον server.");
    }
  };

  const handleCsvUpload = async () => {
    if (!csvFile) {
      setError("⚠️ Επίλεξε CSV αρχείο πρώτα.");
      return;
    }

    const formData = new FormData();
    formData.append("file", csvFile);

    try {
      setError("");
      setCsvResults([]);

      const response = await axios.post(
  "http://127.0.0.1:8000/url-sandbox/upload-csv",
  formData
);

      setCsvResults(response?.data?.results || []);
    } catch (err) {
      console.error("CSV upload failed:", err?.response?.data || err);
      setError(err?.response?.data?.detail || "⚠️ Αποτυχία αποστολής CSV.");
    }
  };

  return (
    <>
      <style>{`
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

        .main {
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

        .topbar div {
          font-size: 16px;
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

        .content {
          padding: 32px;
          overflow-y: auto;
        }

        .section {
          background: white;
          padding: 32px;
          border-radius: 12px;
          box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
          max-width: 800px;
          margin: 0 auto 32px auto;
        }

        .section h2 {
          margin-bottom: 24px;
          font-size: 20px;
          font-weight: 600;
          color: #1e1b4b;
          border-left: 4px solid #7c3aed;
          padding-left: 12px;
        }

        .section input[type="text"],
        .section input[type="file"] {
          width: 100%;
          padding: 12px 14px;
          margin-bottom: 16px;
          border-radius: 8px;
          border: 1px solid #ccc;
          font-size: 14px;
        }

        .section button {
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

        .section button:hover {
          background: #6b21a8;
        }

        .result-box {
          margin-top: 20px;
          font-size: 15px;
          color: #1e1b4b;
          background-color: #f4f4fc;
          padding: 12px 16px;
          border-radius: 8px;
          border-left: 4px solid #7c3aed;
          white-space: pre-wrap;
        }

        .error {
          color: #ef4444;
          margin-top: 16px;
          font-weight: 500;
        }

        ul {
          margin-top: 16px;
          padding-left: 20px;
        }

        ul li {
          color: #1e1b4b;
          margin-bottom: 8px;
          font-size: 14px;
        }
      `}</style>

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

        <main className="main">
          <div className="topbar">
            <div>🔍 URL Sandbox Module</div>
            <div>
              Καλωσήρθες, <strong>{username}</strong>
              <button className="logout-button" onClick={handleLogout}>
                Αποσύνδεση
              </button>
            </div>
          </div>

          <div className="content">
            <div className="section">
              <h2>🧪 Ανάλυση Μοναδικού URL</h2>
              <input
                type="text"
                placeholder="https://example.com"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
              />
              <button onClick={handleUrlAnalysis}>Ανάλυση</button>

              {result && (
                <div className="result-box">
                  <p>
                    <strong>
                      {result === "malicious" ? "❌ Malicious URL" : "✅ Καθαρό URL"}
                    </strong>
                  </p>

                  {typeof probability === "number" && (
                    <p>Πιθανότητα: {(probability * 100).toFixed(2)}%</p>
                  )}

                  {features && typeof features === "object" && (
                    <div>
                      <p><strong>Χαρακτηριστικά:</strong></p>
                      <ul>
                        {Object.entries(features).map(([key, value]) => (
                          <li key={key}>
                            {key}: {String(value)}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}
            </div>

            <div className="section">
              <h2>📁 Ανάλυση Αρχείου CSV με URLs</h2>
              <input
                type="file"
                accept=".csv"
                onChange={(e) => setCsvFile(e.target.files?.[0] || null)}
              />
              <button onClick={handleCsvUpload}>Ανάλυση CSV</button>

              {Array.isArray(csvResults) && csvResults.length > 0 && (
                <ul>
                  {csvResults.map((r, i) => (
                    <li key={i}>
                      {r.url} –{" "}
                      <strong>
                        {r.neural_analysis?.prediction === "malicious"
                          ? "❌ Malicious"
                          : "✅ Καθαρό"}
                      </strong>{" "}
                      {typeof r.neural_analysis?.probability === "number" &&
                        `(${(r.neural_analysis.probability * 100).toFixed(2)}%)`}
                    </li>
                  ))}
                </ul>
              )}
            </div>

            {error && <p className="error">{error}</p>}
          </div>
        </main>
      </div>
    </>
  );
}