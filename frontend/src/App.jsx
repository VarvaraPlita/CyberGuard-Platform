import React, { useEffect } from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";

import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import PhishingChecker from "./pages/PhishingChecker";
import EmailBreachChecker from "./pages/EmailBreachChecker";
import URLSandbox from "./pages/URLSandbox";
import ThreatAnalyzer from "./pages/ThreatAnalyzer";
import Settings from "./pages/Settings";

const ACCENTS = {
  purple: {
    primary: "#7c3aed",
    hover: "#6b21a8",
    sidebarAccent: "#a78bfa",
    sidebarHover: "#c7bfff",
  },
  blue: {
    primary: "#2563eb",
    hover: "#1d4ed8",
    sidebarAccent: "#93c5fd",
    sidebarHover: "#bfdbfe",
  },
  green: {
    primary: "#16a34a",
    hover: "#15803d",
    sidebarAccent: "#86efac",
    sidebarHover: "#bbf7d0",
  },
};

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme || "light");
}

function applyAccent(accent) {
  const cfg = ACCENTS[accent] || ACCENTS.purple;
  document.documentElement.style.setProperty("--primary", cfg.primary);
  document.documentElement.style.setProperty("--primary-hover", cfg.hover);
  document.documentElement.style.setProperty("--sidebar-accent", cfg.sidebarAccent);
  document.documentElement.style.setProperty("--sidebar-hover", cfg.sidebarHover);
}

function App() {
  useEffect(() => {
    const syncSettings = () => {
      const savedTheme = localStorage.getItem("theme") || "light";
      const savedAccent = localStorage.getItem("accent") || "purple";

      applyTheme(savedTheme);
      applyAccent(savedAccent);
    };

    syncSettings();
    window.addEventListener("cg-settings-changed", syncSettings);

    return () => {
      window.removeEventListener("cg-settings-changed", syncSettings);
    };
  }, []);

  return (
    <Router>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/phishing-checker" element={<PhishingChecker />} />
        <Route path="/breached-checker" element={<EmailBreachChecker />} />
        <Route path="/url-sandbox" element={<URLSandbox />} />
        <Route path="/threat-analyzer" element={<ThreatAnalyzer />} />
        <Route path="/settings" element={<Settings />} />
      </Routes>
    </Router>
  );
}

export default App;