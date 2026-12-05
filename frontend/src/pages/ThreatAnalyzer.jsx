import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";

export default function ThreatAnalyzer() {
  const navigate = useNavigate();
  const username = localStorage.getItem("username");
  const [description, setDescription] = useState("");
  const [analysis, setAnalysis] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!username) {
      navigate("/login");
    }
  }, [username, navigate]);

  const handleLogout = () => {
    localStorage.removeItem("username");
    navigate("/");
  };

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setLoading(true);
    setAnalysis("");
    try {
      const response = await axios.post("http://127.0.0.1:8000/threat/analyze", {
        description,
      });
      setAnalysis(response.data.analysis);
    } catch (err) {
      setAnalysis("❌ Αποτυχία επικοινωνίας με τον server ή με το τοπικό μοντέλο Ollama.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <style>{`
        .container {
          display: flex;
          height: 100vh;
          font-family: Inter, sans-serif;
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
        }

        .logout-button {
          background: #ef4444;
          border: none;
          color: white;
          padding: 8px 16px;
          border-radius: 6px;
          cursor: pointer;
        }

        .form-box {
          margin: 32px auto;
          background: white;
          padding: 32px;
          max-width: 600px;
          border-radius: 12px;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        }

        .form-box textarea {
          width: 100%;
          padding: 12px;
          min-height: 160px;
          margin-bottom: 16px;
          border: 1px solid #ccc;
          border-radius: 8px;
          font-family: inherit;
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
        }

        .form-box button:hover {
          background: #6d28d9;
        }

        .result-box {
          margin-top: 24px;
          background: #f9f9ff;
          padding: 20px;
          border-left: 4px solid #7c3aed;
          border-radius: 8px;
          white-space: pre-wrap;
          font-size: 15px;
          color: #1e1b4b;
          box-shadow: 0 2px 6px rgba(0,0,0,0.08);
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
            <div>Threat Analyzer</div>
            <div>
              Καλωσήρθες, <strong>{username}</strong>{" "}
              <button className="logout-button" onClick={handleLogout}>
                Αποσύνδεση
              </button>
            </div>
          </div>

          <div className="form-box">
            <h2>Ανάλυση Ύποπτου Περιεχομένου</h2>
            <form onSubmit={handleAnalyze}>
              <textarea
                placeholder="Εισάγετε περιγραφή ύποπτου email, link, κειμένου ή ενεργειών..."
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                required
              />
              <button type="submit" disabled={loading}>
                {loading ? "Ανάλυση σε εξέλιξη..." : "Ανάλυση Απειλής"}
              </button>
            </form>

            {analysis && (
              <div className="result-box">
                {analysis}
              </div>
            )}
          </div>
        </main>
      </div>
    </>
  );
}
