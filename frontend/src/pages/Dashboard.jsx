import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";

export default function Dashboard() {

  const navigate = useNavigate();
  const username = localStorage.getItem("username");

  const [stats, setStats] = useState({
    emails_analyzed: 0,
    urls_analyzed: 0,
    breach_checks: 0,
    threat_analyses: 0,
  });

  useEffect(() => {

    if (!username) {
      navigate("/login");
      return;
    }

    const fetchStats = async () => {
      try {

        const response = await axios.get("http://127.0.0.1:8000/stats");

        setStats(response.data);

      } catch (error) {

        console.error("Stats error:", error);

      }
    };

    fetchStats();

  }, [username, navigate]);


  const handleLogout = () => {

    localStorage.removeItem("username");
    navigate("/");

  };


  return (

    <>

<style>

{`

*{
box-sizing:border-box;
}

body,html,#root{

margin:0;
padding:0;
height:100%;
font-family:Inter, sans-serif;

}

.dashboard-container{

display:flex;
min-height:100vh;
background:var(--background);
color:var(--text);

}

.sidebar{

width:240px;
background:var(--sidebar);
display:flex;
flex-direction:column;
padding:20px;

}

.sidebar h2{

color:var(--primary);
margin-bottom:30px;

}

.sidebar a{

color:var(--text);
opacity:0.8;
text-decoration:none;
margin-bottom:16px;
font-size:15px;
transition:opacity .2s;

}

.sidebar a:hover{

opacity:1;

}

.main-content{

flex:1;
display:flex;
flex-direction:column;

}

.topbar{

display:flex;
justify-content:space-between;
align-items:center;
padding:16px 32px;
background:var(--surface);
box-shadow:0 2px 6px rgba(0,0,0,.05);

}

.logo{

font-weight:600;
font-size:18px;

}

.logout-button{

margin-left:14px;
background:#ef4444;
border:none;
padding:8px 14px;
color:white;
border-radius:6px;
cursor:pointer;

}

.content-wrapper{

padding:32px;
display:flex;
flex-direction:column;
gap:28px;

}

.cards-section{

display:grid;
grid-template-columns:repeat(auto-fit,minmax(240px,1fr));
gap:24px;

}

/* CARD STYLE */

.card{

background:var(--surface);
padding:24px;
border-radius:10px;
box-shadow:0 2px 8px rgba(0,0,0,.08);
border-left:4px solid var(--primary);

}

.card:hover{

box-shadow:0 4px 16px rgba(0,0,0,.12);

}

.stat-number{

font-size:32px;
font-weight:700;
color:var(--text);
margin-bottom:6px;

}

.stat-label{

font-size:14px;
color:var(--muted-text);

}

/* MAP */

.map-section{

background:var(--surface);
padding:24px;
border-radius:10px;
box-shadow:0 2px 8px rgba(0,0,0,.08);
border-left:4px solid var(--primary);

}

.map-header h3{

margin:0 0 6px 0;
color:var(--text);

}

.map-header p{

margin:0 0 16px 0;
color:var(--muted-text);

}

.map-frame{

width:100%;
height:480px;
border:none;
border-radius:8px;

}

/* INFO BLOCKS */

.activity-section{

display:grid;
grid-template-columns:1fr 1fr;
gap:24px;

}

.activity-box{

background:var(--surface);
padding:24px;
border-radius:10px;
box-shadow:0 2px 8px rgba(0,0,0,.08);
border-left:4px solid var(--primary);

}

.activity-box h3{

margin-top:0;
color:var(--text);

}

.activity-box ul{

margin:0;
padding-left:18px;

}

.activity-box li{

margin-bottom:10px;
color:var(--muted-text);

}

.status-ok{

color:#22c55e;
font-weight:600;

}

.status-dev{

color:#f59e0b;
font-weight:600;

}

@media(max-width:900px){

.activity-section{

grid-template-columns:1fr;

}

.map-frame{

height:360px;

}

}

`}

</style>

<div className="dashboard-container">

<aside className="sidebar">

<h2>CyberGuard</h2>

<a href="/dashboard">Dashboard</a>

<a href="/phishing-checker">Phishing Email Checker</a>

<a href="/breached-checker">Email Breach Checker</a>

<a href="/url-sandbox">URL Sandbox</a>

<a href="/threat-analyzer">Threat Analyzer</a>

<a href="/settings">Settings</a>

</aside>


<main className="main-content">

<div className="topbar">

<div className="logo">Dashboard</div>

<div>

Welcome <b>{username}</b>

<button
className="logout-button"
onClick={handleLogout}
>
Logout
</button>

</div>

</div>


<div className="content-wrapper">

{/* STATS */}

<div className="cards-section">

<div className="card">

<div className="stat-number">
{stats.emails_analyzed}
</div>

<div className="stat-label">
Emails Analyzed
</div>

</div>


<div className="card">

<div className="stat-number">
{stats.urls_analyzed}
</div>

<div className="stat-label">
URLs Analyzed
</div>

</div>


<div className="card">

<div className="stat-number">
{stats.breach_checks}
</div>

<div className="stat-label">
Breach Checks
</div>

</div>


<div className="card">

<div className="stat-number">
{stats.threat_analyses}
</div>

<div className="stat-label">
Threat Analyses
</div>

</div>

</div>


{/* MAP */}

<div className="map-section">

<div className="map-header">

<h3>Live Global Threat Activity</h3>

<p>
External visualization of global cyber activity for situational awareness.
</p>

</div>

<iframe
className="map-frame"
src="https://cyberattackmap.net/embed?autoplay=1"
title="cyber map"
/>

</div>


{/* INFO */}

<div className="activity-section">

<div className="activity-box">

<h3>Modules</h3>

<ul>

<li>Phishing Detector <span className="status-ok">Ready</span></li>

<li>URL Sandbox <span className="status-ok">Ready</span></li>

<li>Email Breach Checker <span className="status-dev">Mock Mode</span></li>

<li>Threat Analyzer <span className="status-ok">Ready</span></li>

</ul>

</div>


<div className="activity-box">

<h3>Platform Info</h3>

<ul>

<li>Dashboard shows live statistics from backend.</li>

<li>Global attack map is external visualization.</li>

<li>Architecture is modular.</li>

<li>Designed for educational demonstration.</li>

</ul>

</div>

</div>

</div>

</main>

</div>

</>

);

}