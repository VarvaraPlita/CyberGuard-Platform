import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";

export default function BreachedChecker() {
  const navigate = useNavigate();
  const username = localStorage.getItem("username");

  const [email, setEmail] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!username) {
      navigate("/");
    }
  }, [username, navigate]);

  const handleLogout = () => {
    localStorage.removeItem("username");
    navigate("/");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setLoading(true);
    setResult(null);

    try {
      const response = await axios.post(
        "http://127.0.0.1:8000/breach/check_email_breach",
        {
          email: email,
        }
      );

      console.log("RESPONSE:", response.data);
      setResult(response.data);
    } catch (error) {
      console.error("Σφάλμα κατά την ανάλυση:", error);

      if (error.response) {
        console.error("Backend response:", error.response.data);
        setResult({
          error: error.response.data?.detail || "Σφάλμα από τον server.",
        });
      } else {
        setResult({ error: "Αποτυχία σύνδεσης με τον server." });
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <style>{`
        .container {
          display: flex;
          min-height: 100vh;
          font-family: Inter, sans-serif;
          background: #f4f4fc;
        }

        .sidebar {
          width: 240px;
          background-color: #1e1b4b;
          display: flex;
          flex-direction: column;
          padding: 20px;
          min-height: 100vh;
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
          padding: 32px;
          background: #f4f4fc;
        }

        .topbar {
          display: flex;
          justify-content: space-between;
          align-items: center;
          background: white;
          padding: 16px 32px;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
          border-radius: 12px;
          gap: 16px;
          flex-wrap: wrap;
        }

        .topbar-right {
          display: flex;
          align-items: center;
          gap: 12px;
          flex-wrap: wrap;
        }

        .logout-button {
          background: #ef4444;
          border: none;
          color: white;
          padding: 8px 16px;
          border-radius: 6px;
          cursor: pointer;
        }

        .logout-button:hover {
          background: #dc2626;
        }

        .form-box {
          margin: 32px auto;
          background: white;
          padding: 32px;
          max-width: 700px;
          border-radius: 12px;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        }

        .form-box h2 {
          margin-top: 0;
          margin-bottom: 20px;
          color: #1e1b4b;
        }

        .form-box input {
          width: 100%;
          padding: 12px;
          margin-bottom: 16px;
          border: 1px solid #ccc;
          border-radius: 8px;
          box-sizing: border-box;
        }

        .form-box button {
          width: 100%;
          padding: 12px;
          background: #7c3aed;
          color: white;
          border: none;
          border-radius: 8px;
          font-weight: bold;
          cursor: pointer;
          transition: background 0.2s ease, opacity 0.2s ease;
        }

        .form-box button:hover {
          background: #6d28d9;
        }

        .form-box button:disabled {
          opacity: 0.7;
          cursor: not-allowed;
        }

        .result {
          margin-top: 24px;
          font-size: 16px;
          color: #1e1b4b;
        }

        .breach-card {
          background: #fafafe;
          border: 1px solid #e5e7eb;
          border-radius: 10px;
          padding: 14px 16px;
          margin-bottom: 14px;
        }

        .breach-title {
          font-size: 16px;
          font-weight: 700;
          color: #1e1b4b;
          margin-bottom: 4px;
        }

        .breach-meta {
          font-size: 14px;
          color: #555;
          margin-bottom: 8px;
        }

        .breach-source {
          font-size: 13px;
          color: #666;
          margin-top: 8px;
        }

        .breach-description {
          margin-top: 8px;
          color: #333;
          line-height: 1.45;
        }

        .summary-box {
          background: #f3f0ff;
          border: 1px solid #ddd6fe;
          color: #312e81;
          border-radius: 10px;
          padding: 12px 14px;
          margin-bottom: 16px;
        }

        .references-list {
          margin-top: 8px;
          padding-left: 18px;
        }
      `}</style>

      <div className="container">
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
            <div>Έλεγχος Email Breach</div>
            <div className="topbar-right">
              <div>
                Καλωσήρθες, <strong>{username}</strong>
              </div>
              <button className="logout-button" onClick={handleLogout}>
                Αποσύνδεση
              </button>
            </div>
          </div>

          <div className="form-box">
            <h2>Έλεγχος Αν Ένα Email Έχει Διαρρεύσει</h2>

            <form onSubmit={handleSubmit}>
              <input
                type="email"
                placeholder="Εισάγετε email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />

              <button type="submit" disabled={loading}>
                {loading ? "Έλεγχος..." : "Έλεγχος"}
              </button>
            </form>

            <div className="result">
              {loading && <p>Γίνεται έλεγχος του email...</p>}

              {result?.error && (
                <p>
                  <strong style={{ color: "red" }}>
                    ❌ {result.error}
                  </strong>
                </p>
              )}

              {result &&
                result.details &&
                Array.isArray(result.details) &&
                !loading && (
                  result.details.length > 0 ? (
                    <>
                      <div className="summary-box">
                        <strong>🔐 Εντοπίστηκε διαρροή.</strong>
                        <div style={{ marginTop: "6px" }}>
                          Το email <strong>{result.email || email}</strong> βρέθηκε σε{" "}
                          <strong>{result.details.length}</strong>{" "}
                          παραβίαση/παραβιάσεις.
                        </div>

                        {Array.isArray(result.sources_checked) &&
                          result.sources_checked.length > 0 && (
                            <div style={{ marginTop: "6px" }}>
                              Πηγές ελέγχου: {result.sources_checked.join(", ")}
                            </div>
                          )}
                      </div>

                      <p style={{ fontWeight: "bold", color: "#1e1b4b" }}>
                        Παραβιάσεις που εντοπίστηκαν:
                      </p>

                      <div style={{ marginTop: "12px" }}>
                        {result.details.map((item, index) => {
                          const exposedRaw =
                            item.leaked_data || item.exposed_data || "";

                          const exposedList = exposedRaw
                            ? exposedRaw
                                .split(";")
                                .map((d) => d.trim())
                                .filter(Boolean)
                            : [];

                          const references = Array.isArray(item.references)
                            ? item.references.filter(Boolean)
                            : [];

                          return (
                            <div key={index} className="breach-card">
                              <div className="breach-title">
                                {item.platform || "Unknown breach"}
                                {item.domain ? ` (${item.domain})` : ""}
                              </div>

                              <div className="breach-meta">
                                <strong>Ημερομηνία:</strong>{" "}
                                {item.breach_date || "Unknown date"}
                              </div>

                              {exposedList.length > 0 && (
                                <div>
                                  <strong>Εκτεθειμένα δεδομένα:</strong>
                                  <ul style={{ marginTop: "6px", paddingLeft: "18px" }}>
                                    {exposedList.map((d, i) => (
                                      <li key={i}>{d}</li>
                                    ))}
                                  </ul>
                                </div>
                              )}

                              {item.xposed_records && (
                                <div className="breach-meta">
                                  <strong>Records:</strong> {item.xposed_records}
                                </div>
                              )}

                              {item.risk_level && (
                                <div className="breach-meta">
                                  <strong>Risk:</strong> {item.risk_level}
                                </div>
                              )}

                              {item.description && (
                                <div className="breach-description">
                                  <strong>Περιγραφή:</strong> {item.description}
                                </div>
                              )}

                              {references.length > 0 && (
                                <div style={{ marginTop: "8px" }}>
                                  <strong>References:</strong>
                                  <ul className="references-list">
                                    {references.map((ref, i) => (
                                      <li key={i}>{ref}</li>
                                    ))}
                                  </ul>
                                </div>
                              )}

                              {item.source && (
                                <div className="breach-source">
                                  Source: {item.source}
                                </div>
                              )}
                            </div>
                          );
                        })}
                      </div>
                    </>
                  ) : (
                    <p>
                      <strong style={{ color: "green" }}>
                        ✅ Το email δεν βρέθηκε σε παραβιάσεις.
                      </strong>
                    </p>
                  )
                )}
            </div>
          </div>
        </main>
      </div>
    </>
  );
}