import React, { useEffect, useState } from "react";
import { useNavigate, Link } from "react-router-dom";

const ACCENTS = {
  purple: { primary: "#7c3aed", hover: "#6b21a8", sidebarAccent: "#a78bfa", sidebarHover: "#c7bfff" },
  blue:   { primary: "#2563eb", hover: "#1d4ed8", sidebarAccent: "#93c5fd", sidebarHover: "#bfdbfe" },
  green:  { primary: "#16a34a", hover: "#15803d", sidebarAccent: "#86efac", sidebarHover: "#bbf7d0" }
};

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
}

function applyAccent(accent) {
  const cfg = ACCENTS[accent] || ACCENTS.purple;
  document.documentElement.style.setProperty("--primary", cfg.primary);
  document.documentElement.style.setProperty("--primary-hover", cfg.hover);
  document.documentElement.style.setProperty("--sidebar-accent", cfg.sidebarAccent);
  document.documentElement.style.setProperty("--sidebar-hover", cfg.sidebarHover);
}

export default function Settings() {
  const navigate = useNavigate();
  const username = localStorage.getItem("username");

  const [theme, setTheme] = useState(localStorage.getItem("theme") || "light");
  const [accent, setAccent] = useState(localStorage.getItem("accent") || "purple");

  useEffect(() => {
    if (!username) navigate("/login");
  }, [username, navigate]);

  // Apply settings on first render (so entering Settings reflects current state)
  useEffect(() => {
    applyTheme(theme);
    applyAccent(accent);
  }, []); // run once

  useEffect(() => {
    localStorage.setItem("theme", theme);
    applyTheme(theme);

    // notify app-level listeners (optional but useful)
    window.dispatchEvent(new CustomEvent("cg-settings-changed", { detail: { theme, accent } }));
  }, [theme]);

  useEffect(() => {
    localStorage.setItem("accent", accent);
    applyAccent(accent);

    // notify app-level listeners (optional but useful)
    window.dispatchEvent(new CustomEvent("cg-settings-changed", { detail: { theme, accent } }));
  }, [accent]);

  const handleLogout = () => {
    localStorage.removeItem("username");
    navigate("/");
  };

  return (
    <>
      <style>{`
        /* IMPORTANT:
           Δεν ξαναγράφουμε εδώ --primary/--sidebar-accent γιατί θα ακυρώνεις το accent από Settings.
           Κρατάμε ΜΟΝΟ base variables + dark overrides.
        */
        :root {
          --bg: #f5f5fa;
          --surface: #ffffff;
          --text: #1e1b4b;
          --sidebar: #1e1b4b;
          --sidebar-text: #e0e0e0;
          --danger: #ef4444;
          --danger-hover: #dc2626;
        }

        [data-theme="dark"] {
          --bg: #0b1020;
          --surface: #111833;
          --text: #e9e7ff;
          --sidebar: #0f1630;
          --sidebar-text: #e9e7ff;
        }

        * { box-sizing: border-box; }

        body, html, #root {
          margin: 0;
          padding: 0;
          font-family: Inter, sans-serif;
          height: 100%;
          background: var(--bg);
          color: var(--text);
        }

        .dashboard-container { display: flex; height: 100vh; }
        .sidebar { width: 240px; background: var(--sidebar); padding: 20px; display: flex; flex-direction: column; }
        .sidebar h2 { color: var(--sidebar-accent, #a78bfa); margin-bottom: 30px; }
        .sidebar a { color: var(--sidebar-text); text-decoration: none; margin-bottom: 16px; font-size: 15px; }
        .sidebar a:hover { color: var(--sidebar-hover, #c7bfff); }

        .main { flex: 1; display: flex; flex-direction: column; }
        .topbar {
          display: flex; justify-content: space-between; align-items: center;
          background: var(--surface); padding: 16px 32px;
          box-shadow: 0px 2px 6px rgba(0,0,0,0.05);
        }

        .logout-button {
          background: var(--danger);
          border: none; color: white; padding: 8px 14px;
          border-radius: 6px; cursor: pointer; font-size: 13px;
          margin-left: 16px;
        }
        .logout-button:hover { background: var(--danger-hover); }

        .content { padding: 32px; overflow-y: auto; }

        .card {
          max-width: 650px;
          margin: 0 auto;
          background: var(--surface);
          padding: 28px;
          border-radius: 12px;
          box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        }

        .row { margin-bottom: 18px; }
        label { display: block; margin-bottom: 8px; font-weight: 600; }

        select {
          width: 100%;
          padding: 12px 14px;
          border-radius: 8px;
          border: 1px solid #ccc;
          font-size: 14px;
          background: white;
        }

        .hint {
          margin-top: 16px;
          font-size: 14px;
          background: rgba(124, 58, 237, 0.08);
          padding: 12px 14px;
          border-radius: 8px;
          border-left: 4px solid var(--primary, #7c3aed);
        }
      `}</style>

      <div className="dashboard-container">
        <aside className="sidebar">
          <h2>CyberGuard</h2>
          <Link to="/dashboard">Αρχική</Link>
          <Link to="/phishing-checker">Phishing Email Checker</Link>
          <Link to="/breached-checker">Email Breach Checker</Link>
          <Link to="/url-sandbox">URL Sandbox</Link>
          <Link to="/threat-analyzer">Threat Analyzer</Link>
          <Link to="/settings">Ρυθμίσεις</Link>
        </aside>

        <main className="main">
          <div className="topbar">
            <div>Ρυθμίσεις</div>
            <div>
              Καλωσήρθες, <strong>{username}</strong>
              <button className="logout-button" onClick={handleLogout}>Αποσύνδεση</button>
            </div>
          </div>

          <div className="content">
            <div className="card">
              <h2 style={{ marginTop: 0 }}>Εμφάνιση</h2>

              <div className="row">
                <label>Theme</label>
                <select value={theme} onChange={(e) => setTheme(e.target.value)}>
                  <option value="light">Light</option>
                  <option value="dark">Dark</option>
                </select>
              </div>

              <div className="row">
                <label>Accent Color</label>
                <select value={accent} onChange={(e) => setAccent(e.target.value)}>
                  <option value="purple">Purple</option>
                  <option value="blue">Blue</option>
                  <option value="green">Green</option>
                </select>
              </div>

              <div className="hint">
                Οι ρυθμίσεις αποθηκεύονται αυτόματα στη συσκευή σου και εφαρμόζονται σε όλη την πλατφόρμα.
              </div>
            </div>
          </div>
        </main>
      </div>
    </>
  );
}
