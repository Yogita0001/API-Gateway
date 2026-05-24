import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import json
import os
import time
import random
import uuid
import hashlib
import hmac
from datetime import datetime, timedelta
from dataclasses import dataclass, field, asdict
from typing import Optional, List, Dict

# ═══════════════════════════════════════════════════════════════
# PAGE CONFIG
# ═══════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="AutoAgent · Mission Control",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════════════
# CONSTANTS
# ═══════════════════════════════════════════════════════════════
API_CONFIG_FILE = "api_configs.json"
WORKFLOW_FILE = "workflows.json"

AGENT_TYPES = {
    "data_processor": {"name": "Data Processor",    "icon": "🗄️",  "color": "#4d7cfe"},
    "social_media":   {"name": "Social Media",      "icon": "📣",  "color": "#00e5a0"},
    "analytics":      {"name": "Analytics",         "icon": "📊",  "color": "#ff9f43"},
    "notification":   {"name": "Notification",      "icon": "🔔",  "color": "#a78bfa"},
    "scraper":        {"name": "Web Scraper",        "icon": "🕷️",  "color": "#00d4ff"},
    "ml_pipeline":    {"name": "ML Pipeline",       "icon": "🧠",  "color": "#ff4d6a"},
}

WORKFLOW_TRIGGERS = [
    "Upload Data", "Schedule (Cron)", "API Webhook", "Manual Trigger", "Event Stream", "Database Watch"]
WORKFLOW_ACTIONS = ["Data Agent", "Analytics Agent", "Social Agent",
                    "Notification Agent", "ML Pipeline", "Scraper Agent"]
WORKFLOW_APIS = ["Analytics API", "Slack API", "Database API",
                 "ML Model API", "Notification API", "Stripe API"]

# ═══════════════════════════════════════════════════════════════
# MASTER CSS  — ultra-market grade
# ═══════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;700&family=Syne:wght@400;500;600;700;800&family=Orbitron:wght@400;500;600;700;900&display=swap');

/* ── RESET ── */
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}

/* ── BASE ── */
html,body,.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"]{
  background:#020308 !important;
  color:#c8d0e8 !important;
  font-family:'Syne',sans-serif !important;
}

/* ── ANIMATED MULTI-LAYER BACKGROUND ── */
[data-testid="stAppViewContainer"]::before{
  content:'';
  position:fixed;inset:0;z-index:0;pointer-events:none;
  background:
    radial-gradient(ellipse 80% 50% at 20% 10%, rgba(77,124,254,0.07) 0%, transparent 60%),
    radial-gradient(ellipse 60% 40% at 80% 80%, rgba(167,139,250,0.05) 0%, transparent 50%),
    radial-gradient(ellipse 40% 30% at 60% 30%, rgba(0,229,160,0.04) 0%, transparent 40%),
    linear-gradient(180deg,#020308 0%,#030510 50%,#020308 100%);
}
/* Subtle grid */
[data-testid="stAppViewContainer"]::after{
  content:'';
  position:fixed;inset:0;z-index:0;pointer-events:none;
  background-image:
    linear-gradient(rgba(77,124,254,0.035) 1px,transparent 1px),
    linear-gradient(90deg,rgba(77,124,254,0.035) 1px,transparent 1px);
  background-size:48px 48px;
  mask-image:radial-gradient(ellipse 100% 100% at 50% 0%,black 30%,transparent 80%);
}

/* ── HIDE CHROME ── */
#MainMenu,footer,[data-testid="stToolbar"],
[data-testid="stDecoration"],[data-testid="stStatusWidget"]{display:none!important}

/* ── SCROLLBAR ── */
::-webkit-scrollbar{width:3px;height:3px}
::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:#131830;border-radius:99px}

/* ── BLOCK CONTAINER ── */
.block-container{padding:32px 28px 80px!important;max-width:100%!important}
[data-testid="stVerticalBlock"]>div{gap:6px!important}

/* ══════════════════════════════════════
   SIDEBAR
══════════════════════════════════════ */
section[data-testid="stSidebar"]{
  background:#010206!important;
  border-right:1px solid rgba(77,124,254,0.08)!important;
  min-width:230px!important;width:230px!important;
}
section[data-testid="stSidebar"]>div{padding:18px 16px!important;width:230px!important}
section[data-testid="stSidebar"] *{color:#6070a0!important}
section[data-testid="stSidebar"] .stRadio label p{
  color:#6070a0!important;font-size:0.82rem!important;font-weight:500!important;
  white-space:nowrap!important;font-family:'Syne',sans-serif!important;
}
.stRadio [data-baseweb="radio"]{
  padding:9px 12px!important;border-radius:8px!important;margin:2px 0!important;
  cursor:pointer!important;transition:all 0.18s!important;
  border:1px solid transparent!important;
}
.stRadio [data-baseweb="radio"]:hover{
  background:rgba(77,124,254,0.07)!important;
  border-color:rgba(77,124,254,0.18)!important;
}
.stRadio [aria-checked="true"]{
  background:rgba(77,124,254,0.1)!important;
  border-color:rgba(77,124,254,0.28)!important;
}
.stRadio [aria-checked="true"] p{color:#4d7cfe!important}
.stRadio>div{gap:0!important}

/* ══════════════════════════════════════
   BUTTONS
══════════════════════════════════════ */
.stButton>button{
  background:rgba(10,12,28,0.9)!important;
  color:#4d7cfe!important;
  border:1px solid rgba(77,124,254,0.25)!important;
  border-radius:8px!important;
  font-family:'JetBrains Mono',monospace!important;
  font-size:0.7rem!important;letter-spacing:0.3px!important;
  padding:9px 14px!important;
  transition:all 0.18s!important;
  width:100%!important;min-height:38px!important;
  position:relative;overflow:hidden;
}
.stButton>button::before{
  content:'';position:absolute;inset:0;
  background:linear-gradient(135deg,rgba(77,124,254,0.1),transparent);
  opacity:0;transition:opacity 0.2s;
}
.stButton>button:hover{
  border-color:#4d7cfe!important;
  box-shadow:0 0 24px rgba(77,124,254,0.18),0 0 0 1px rgba(77,124,254,0.1)!important;
  transform:translateY(-1px)!important;
  color:#7aa3fe!important;
}
.stButton>button:hover::before{opacity:1}

/* ══════════════════════════════════════
   INPUTS
══════════════════════════════════════ */
.stSelectbox>div>div,
.stTextInput>div>div>input,
.stNumberInput>div>div>input,
.stTextArea>div>div>textarea{
  background:rgba(6,8,20,0.95)!important;
  border:1px solid rgba(255,255,255,0.07)!important;
  color:#c8d0e8!important;border-radius:8px!important;
  font-family:'JetBrains Mono',monospace!important;font-size:0.73rem!important;
}
.stSelectbox>div>div:focus-within,
.stTextInput>div>div:focus-within,
.stTextArea>div>div:focus-within{
  border-color:rgba(77,124,254,0.45)!important;
  box-shadow:0 0 0 3px rgba(77,124,254,0.08)!important;
}
[data-testid="stMain"] label[data-testid="stWidgetLabel"] p{
  font-family:'JetBrains Mono',monospace!important;
  font-size:0.62rem!important;letter-spacing:1.5px!important;
  color:#2a3555!important;text-transform:uppercase!important;
}

/* ══════════════════════════════════════
   METRICS
══════════════════════════════════════ */
[data-testid="metric-container"]{
  background:linear-gradient(135deg,rgba(8,10,24,0.95) 0%,rgba(10,13,30,0.95) 100%)!important;
  border:1px solid rgba(255,255,255,0.055)!important;
  border-radius:12px!important;padding:18px!important;
  transition:all 0.22s!important;backdrop-filter:blur(10px);
}
[data-testid="metric-container"]:hover{
  border-color:rgba(77,124,254,0.2)!important;
  transform:translateY(-2px)!important;
  box-shadow:0 8px 32px rgba(0,0,0,0.4)!important;
}
[data-testid="stMetricLabel"]{
  font-family:'JetBrains Mono',monospace!important;
  font-size:0.58rem!important;letter-spacing:2px!important;
  color:#1e2840!important;text-transform:uppercase!important;
}
[data-testid="stMetricValue"]{
  font-family:'Orbitron',sans-serif!important;
  font-size:1.9rem!important;letter-spacing:1px!important;
  color:#4d7cfe!important;line-height:1.1!important;
}
[data-testid="stMetricDelta"]{
  font-family:'JetBrains Mono',monospace!important;font-size:0.62rem!important;
}
[data-testid="column"]:nth-child(1) [data-testid="stMetricValue"]{color:#4d7cfe!important}
[data-testid="column"]:nth-child(1) [data-testid="metric-container"]{border-bottom:2px solid rgba(77,124,254,0.5)!important}
[data-testid="column"]:nth-child(2) [data-testid="stMetricValue"]{color:#00e5a0!important}
[data-testid="column"]:nth-child(2) [data-testid="metric-container"]{border-bottom:2px solid rgba(0,229,160,0.5)!important}
[data-testid="column"]:nth-child(3) [data-testid="stMetricValue"]{color:#ff9f43!important}
[data-testid="column"]:nth-child(3) [data-testid="metric-container"]{border-bottom:2px solid rgba(255,159,67,0.5)!important}
[data-testid="column"]:nth-child(4) [data-testid="stMetricValue"]{color:#ff4d6a!important}
[data-testid="column"]:nth-child(4) [data-testid="metric-container"]{border-bottom:2px solid rgba(255,77,106,0.5)!important}
[data-testid="column"]:nth-child(5) [data-testid="stMetricValue"]{color:#a78bfa!important}
[data-testid="column"]:nth-child(5) [data-testid="metric-container"]{border-bottom:2px solid rgba(167,139,250,0.5)!important}
[data-testid="column"]:nth-child(6) [data-testid="stMetricValue"]{color:#00d4ff!important}
[data-testid="column"]:nth-child(6) [data-testid="metric-container"]{border-bottom:2px solid rgba(0,212,255,0.5)!important}

/* ══════════════════════════════════════
   TABS
══════════════════════════════════════ */
.stTabs [data-baseweb="tab-list"]{
  background:rgba(6,8,18,0.95)!important;border-radius:10px!important;
  padding:4px!important;gap:2px!important;
  border:1px solid rgba(255,255,255,0.04)!important;
}
.stTabs [data-baseweb="tab"]{
  background:transparent!important;color:#2a3555!important;border-radius:7px!important;
  font-family:'JetBrains Mono',monospace!important;font-size:0.62rem!important;
  letter-spacing:1px!important;text-transform:uppercase!important;
}
.stTabs [aria-selected="true"]{
  background:rgba(77,124,254,0.12)!important;color:#4d7cfe!important;
  box-shadow:0 0 16px rgba(77,124,254,0.08)!important;
}

/* ══════════════════════════════════════
   PROGRESS
══════════════════════════════════════ */
.stProgress>div>div{
  background:linear-gradient(90deg,#4d7cfe,#00d4ff,#a78bfa)!important;
  border-radius:4px!important;box-shadow:0 0 10px rgba(77,124,254,0.4)!important;
}

/* ══════════════════════════════════════
   EXPANDER
══════════════════════════════════════ */
.streamlit-expanderHeader{
  background:rgba(8,10,22,0.95)!important;
  border:1px solid rgba(255,255,255,0.05)!important;border-radius:9px!important;
  font-family:'JetBrains Mono',monospace!important;font-size:0.67rem!important;
  color:#2a3555!important;
}
.streamlit-expanderContent{
  background:rgba(5,6,16,0.98)!important;
  border:1px solid rgba(255,255,255,0.04)!important;border-top:none!important;
  border-radius:0 0 9px 9px!important;
}

/* ══════════════════════════════════════
   DATAFRAME
══════════════════════════════════════ */
[data-testid="stDataFrame"]{
  border:1px solid rgba(255,255,255,0.055)!important;
  border-radius:12px!important;overflow:hidden!important;
}
[data-testid="stDataFrame"] thead tr th{
  background:rgba(8,10,22,0.98)!important;
  font-family:'JetBrains Mono',monospace!important;
  font-size:0.6rem!important;letter-spacing:1px!important;
  color:#2a3555!important;text-transform:uppercase!important;
}

/* ══════════════════════════════════════
   ALERTS
══════════════════════════════════════ */
.stSuccess{background:rgba(0,229,160,0.07)!important;border:1px solid rgba(0,229,160,0.2)!important;border-radius:8px!important}
.stError  {background:rgba(255,77,106,0.07)!important;border:1px solid rgba(255,77,106,0.2)!important;border-radius:8px!important}
.stInfo   {background:rgba(77,124,254,0.07)!important;border:1px solid rgba(77,124,254,0.2)!important;border-radius:8px!important}
.stWarning{background:rgba(255,159,67,0.07)!important;border:1px solid rgba(255,159,67,0.2)!important;border-radius:8px!important}

hr{border-color:rgba(255,255,255,0.04)!important;margin:6px 0!important}

/* ══════════════════════════════════════
   CUSTOM COMPONENTS
══════════════════════════════════════ */

/* ── LIVE TICKER BAR ── */
.ticker-bar{
  background:rgba(5,7,18,0.95);
  border:1px solid rgba(77,124,254,0.12);
  border-radius:10px;padding:10px 20px;
  display:flex;align-items:center;gap:32px;
  flex-wrap:wrap;margin-bottom:20px;
  backdrop-filter:blur(20px);
  overflow:hidden;position:relative;
}
.ticker-bar::before{
  content:'';position:absolute;top:0;left:0;right:0;height:1px;
  background:linear-gradient(90deg,transparent,rgba(77,124,254,0.5),rgba(0,212,255,0.4),transparent);
}
.ticker-item{
  font-family:'JetBrains Mono',monospace;font-size:0.68rem;
  display:flex;align-items:center;gap:8px;white-space:nowrap;
}
.ticker-label{color:#1e2840;letter-spacing:1px;text-transform:uppercase;font-size:0.58rem}
.ticker-val{font-weight:700;letter-spacing:0.5px}
.ticker-dot{width:6px;height:6px;border-radius:50%;flex-shrink:0}
.t-blue{color:#4d7cfe}.t-green{color:#00e5a0}.t-orange{color:#ff9f43}
.t-red{color:#ff4d6a}.t-purple{color:#a78bfa}.t-cyan{color:#00d4ff}
.dot-green{background:#00e5a0;box-shadow:0 0 8px #00e5a0;animation:pulse 1.5s infinite}
.dot-red  {background:#ff4d6a;box-shadow:0 0 8px #ff4d6a}
.dot-blue {background:#4d7cfe;box-shadow:0 0 8px #4d7cfe;animation:pulse 1.5s infinite}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.5;transform:scale(1.6)}}

/* ── PAGE HEADER ── */
.page-header{
  padding:6px 0 18px;border-bottom:1px solid rgba(255,255,255,0.04);
  margin-bottom:20px;display:flex;align-items:flex-end;
  justify-content:space-between;flex-wrap:wrap;gap:10px;
  position:relative;
}
.page-header::after{
  content:'';position:absolute;bottom:-1px;left:0;
  width:100px;height:1px;
  background:linear-gradient(90deg,#4d7cfe,transparent);
}
.page-title{
  font-family:'Orbitron',sans-serif;font-size:1.9rem;
  letter-spacing:3px;color:#e4e8f8;line-height:1.15;font-weight:700;
}
.page-subtitle{
  font-family:'JetBrains Mono',monospace;font-size:0.6rem;
  color:#1e2840;letter-spacing:2.5px;margin-top:5px;text-transform:uppercase;
}

/* ── SECTION LABEL ── */
.sec-lbl{
  font-family:'JetBrains Mono',monospace;font-size:0.58rem;
  letter-spacing:3.5px;color:#1e2840;text-transform:uppercase;
  margin:20px 0 10px;display:flex;align-items:center;gap:10px;
}
.sec-lbl::before{content:'';width:16px;height:1px;background:#4d7cfe;flex-shrink:0}
.sec-lbl::after{content:'';flex:1;height:1px;background:linear-gradient(90deg,rgba(77,124,254,0.15),transparent)}

/* ── GLASS CARD ── */
.glass-card{
  background:linear-gradient(135deg,rgba(10,13,30,0.95),rgba(7,9,22,0.98));
  border:1px solid rgba(255,255,255,0.055);border-radius:14px;
  padding:20px;backdrop-filter:blur(20px);
  position:relative;overflow:hidden;transition:all 0.22s;
}
.glass-card:hover{
  border-color:rgba(77,124,254,0.2);transform:translateY(-2px);
  box-shadow:0 16px 48px rgba(0,0,0,0.5);
}
.glass-card::before{
  content:'';position:absolute;inset:0;pointer-events:none;
  background:linear-gradient(135deg,rgba(77,124,254,0.03),transparent 50%);
}

/* ── KPI CARD ── */
.kpi-card{
  background:linear-gradient(135deg,rgba(8,10,24,0.97),rgba(10,12,28,0.97));
  border:1px solid rgba(255,255,255,0.055);border-radius:14px;
  padding:18px 20px;position:relative;overflow:hidden;transition:all 0.22s;
}
.kpi-card:hover{transform:translateY(-2px);box-shadow:0 12px 40px rgba(0,0,0,0.45)}
.kpi-card::after{
  content:'';position:absolute;top:0;left:0;right:0;height:2px;border-radius:14px 14px 0 0;
}
.kpi-blue::after  {background:linear-gradient(90deg,#4d7cfe,#00d4ff)}
.kpi-green::after {background:linear-gradient(90deg,#00e5a0,#00d4ff)}
.kpi-orange::after{background:linear-gradient(90deg,#ff9f43,#ffd60a)}
.kpi-red::after   {background:linear-gradient(90deg,#ff4d6a,#ff9f43)}
.kpi-purple::after{background:linear-gradient(90deg,#a78bfa,#4d7cfe)}
.kpi-cyan::after  {background:linear-gradient(90deg,#00d4ff,#00e5a0)}
.kpi-label{
  font-family:'JetBrains Mono',monospace;font-size:0.56rem;
  letter-spacing:2.5px;color:#1e2840;text-transform:uppercase;margin-bottom:8px;
}
.kpi-val{
  font-family:'Orbitron',sans-serif;font-size:2.2rem;
  letter-spacing:1px;line-height:1;margin-bottom:5px;font-weight:700;
}
.kpi-blue   .kpi-val{color:#4d7cfe}
.kpi-green  .kpi-val{color:#00e5a0}
.kpi-orange .kpi-val{color:#ff9f43}
.kpi-red    .kpi-val{color:#ff4d6a}
.kpi-purple .kpi-val{color:#a78bfa}
.kpi-cyan   .kpi-val{color:#00d4ff}
.kpi-sub{font-family:'JetBrains Mono',monospace;font-size:0.6rem;color:#2a3555}
.kpi-trend{
  font-family:'JetBrains Mono',monospace;font-size:0.6rem;
  display:flex;align-items:center;gap:4px;margin-top:6px;
}
.trend-up  {color:#00e5a0}.trend-down{color:#ff4d6a}.trend-flat{color:#ff9f43}
.kpi-icon{
  position:absolute;bottom:14px;right:16px;font-size:2.2rem;
  opacity:0.07;transform:rotate(-10deg);
}

/* ── AGENT CARD ── */
.agent-card-wrap{
  background:rgba(8,10,22,0.97);border:1px solid rgba(255,255,255,0.055);
  border-radius:16px;padding:22px 24px;margin-bottom:4px;
  position:relative;overflow:hidden;transition:all 0.22s;
}
.agent-card-wrap.running{
  border-color:rgba(0,229,160,0.3);
  box-shadow:0 0 32px rgba(0,229,160,0.06);
}
.agent-card-wrap::before{
  content:'';position:absolute;top:0;left:0;right:0;height:3px;
  transition:all 0.3s;
}
.agent-card-wrap.running::before{
  animation:shimmer 2s linear infinite;
  background:linear-gradient(90deg,#00e5a0,#4d7cfe,#a78bfa,#00e5a0);
  background-size:200% 100%;
}
@keyframes shimmer{0%{background-position:200% 0}100%{background-position:-200% 0}}

/* ── STATUS BADGES ── */
.badge{
  font-family:'JetBrains Mono',monospace;font-size:0.58rem;
  padding:4px 12px;border-radius:20px;letter-spacing:1px;
  text-transform:uppercase;border:1px solid;white-space:nowrap;
  display:inline-flex;align-items:center;gap:5px;
}
.badge-green {color:#00e5a0;border-color:rgba(0,229,160,0.3);background:rgba(0,229,160,0.08)}
.badge-red   {color:#ff4d6a;border-color:rgba(255,77,106,0.3);background:rgba(255,77,106,0.08)}
.badge-blue  {color:#4d7cfe;border-color:rgba(77,124,254,0.3);background:rgba(77,124,254,0.08)}
.badge-orange{color:#ff9f43;border-color:rgba(255,159,67,0.3);background:rgba(255,159,67,0.08)}
.badge-purple{color:#a78bfa;border-color:rgba(167,139,250,0.3);background:rgba(167,139,250,0.08)}
.badge-grey  {color:#3a4565;border-color:rgba(255,255,255,0.07);background:rgba(255,255,255,0.02)}

/* ── STAT BLOCK ── */
.stat-block{
  display:flex;gap:0;border:1px solid rgba(255,255,255,0.055);
  border-radius:10px;overflow:hidden;
}
.stat-cell{
  flex:1;padding:12px 14px;text-align:center;
  border-right:1px solid rgba(255,255,255,0.055);
}
.stat-cell:last-child{border-right:none}
.stat-num{
  font-family:'Orbitron',sans-serif;font-size:1.5rem;
  font-weight:700;line-height:1;
}
.stat-lbl{
  font-family:'JetBrains Mono',monospace;font-size:0.5rem;
  color:#1e2840;letter-spacing:1.5px;text-transform:uppercase;margin-top:4px;
}

/* ── API ROW ── */
.api-row{
  background:rgba(8,10,22,0.97);border:1px solid rgba(255,255,255,0.055);
  border-radius:12px;padding:14px 18px;margin-bottom:7px;
  display:flex;align-items:center;gap:14px;transition:all 0.18s;
}
.api-row:hover{border-color:rgba(77,124,254,0.18);background:rgba(77,124,254,0.03)}
.api-row.connected{border-left:3px solid rgba(0,229,160,0.5)}
.api-row.error    {border-left:3px solid rgba(255,77,106,0.5)}
.http-pill{
  font-family:'JetBrains Mono',monospace;font-size:0.62rem;font-weight:700;
  padding:4px 10px;border-radius:5px;letter-spacing:0.3px;flex-shrink:0;
}
.m-GET   {background:rgba(0,229,160,0.1);color:#00e5a0;border:1px solid rgba(0,229,160,0.3)}
.m-POST  {background:rgba(77,124,254,0.1);color:#4d7cfe;border:1px solid rgba(77,124,254,0.3)}
.m-PUT   {background:rgba(255,159,67,0.1);color:#ff9f43;border:1px solid rgba(255,159,67,0.3)}
.m-DELETE{background:rgba(255,77,106,0.1);color:#ff4d6a;border:1px solid rgba(255,77,106,0.3)}
.m-PATCH {background:rgba(167,139,250,0.1);color:#a78bfa;border:1px solid rgba(167,139,250,0.3)}

/* ── WORKFLOW CARD ── */
.wf-card{
  background:rgba(8,10,22,0.97);border:1px solid rgba(255,255,255,0.055);
  border-radius:14px;padding:18px 20px;margin-bottom:8px;transition:all 0.2s;
  position:relative;overflow:hidden;
}
.wf-card.active::before{
  content:'';position:absolute;left:0;top:0;bottom:0;width:3px;
  background:linear-gradient(180deg,#00e5a0,#4d7cfe);border-radius:3px 0 0 3px;
}
.wf-node{
  background:rgba(77,124,254,0.08);border:1px solid rgba(77,124,254,0.2);
  border-radius:6px;padding:5px 12px;
  font-family:'JetBrains Mono',monospace;font-size:0.6rem;color:#4d7cfe;white-space:nowrap;
}
.wf-arrow{color:#1e2840;font-size:0.75rem;font-weight:700}
.wf-pipeline{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:10px 0}

/* ── PIPELINE DIAGRAM ── */
.pipeline-wrap{
  background:rgba(6,8,20,0.98);border:1px solid rgba(255,255,255,0.055);
  border-radius:16px;padding:24px;position:relative;overflow:hidden;
}
.pipeline-wrap::before{
  content:'';position:absolute;top:0;left:0;right:0;height:1px;
  background:linear-gradient(90deg,transparent,#4d7cfe,#00d4ff,#a78bfa,transparent);
  animation:glow-line 3s ease-in-out infinite;
}
@keyframes glow-line{0%,100%{opacity:.3}50%{opacity:1}}
.pd-label{
  font-family:'JetBrains Mono',monospace;font-size:0.55rem;
  letter-spacing:4px;color:#4d7cfe;text-transform:uppercase;
  text-align:center;margin-bottom:20px;
}
.pd-row{
  display:flex;align-items:center;justify-content:center;gap:0;
  flex-wrap:nowrap;overflow-x:auto;padding:8px 0;
}
.pd-node{
  background:rgba(10,12,26,0.98);border:1px solid rgba(255,255,255,0.07);
  border-radius:12px;padding:14px 16px;text-align:center;min-width:88px;
  flex-shrink:0;transition:all 0.3s;position:relative;overflow:hidden;
}
.pd-node.n-active{
  border-color:#4d7cfe;
  box-shadow:0 0 24px rgba(77,124,254,0.3),0 0 0 1px rgba(77,124,254,0.2);
}
.pd-node.n-active::after{
  content:'';position:absolute;bottom:0;left:0;right:0;height:2px;
  background:linear-gradient(90deg,#4d7cfe,#00d4ff);
  animation:node-pulse 1s ease-in-out infinite alternate;
}
@keyframes node-pulse{0%{opacity:.4}100%{opacity:1}}
.pd-node.n-done{border-color:rgba(0,229,160,0.4);box-shadow:0 0 14px rgba(0,229,160,0.1)}
.pd-node.n-err {border-color:rgba(255,77,106,0.5)}
.pd-icon{font-size:1.3rem;margin-bottom:5px}
.pd-name{font-family:'JetBrains Mono',monospace;font-size:0.52rem;color:#2a3555;letter-spacing:0.5px}
.pd-node.n-active .pd-name{color:#4d7cfe}
.pd-node.n-done   .pd-name{color:#00e5a0}
.pd-wire{height:2px;width:34px;flex-shrink:0;background:rgba(255,255,255,0.04);position:relative;overflow:hidden}
.pd-wire.w-active{background:rgba(77,124,254,0.15)}
.pd-wire.w-active::after{
  content:'';position:absolute;top:0;left:-100%;bottom:0;width:100%;
  background:linear-gradient(90deg,transparent,#4d7cfe,#00d4ff,transparent);
  animation:wflow .85s linear infinite;
}
@keyframes wflow{0%{left:-100%}100%{left:100%}}
.pd-wire.w-done{background:rgba(0,229,160,0.3)}

/* ── LOG TERMINAL ── */
.log-term{
  background:#020408;border:1px solid rgba(255,255,255,0.04);
  border-radius:12px;padding:16px 18px;
  font-family:'JetBrains Mono',monospace;font-size:0.68rem;
  line-height:1.9;max-height:380px;overflow-y:auto;
  position:relative;
}
.log-term::before{
  content:'● ● ●';position:absolute;top:10px;left:16px;
  font-size:0.45rem;color:#1e2840;letter-spacing:5px;
}
.log-term-inner{margin-top:16px}
.ll-ts  {color:#141a2e}
.ll-info{color:#4d7cfe}.ll-ok{color:#00e5a0}.ll-warn{color:#ff9f43}
.ll-err {color:#ff4d6a}.ll-dbg{color:#a78bfa}.ll-sys{color:#00d4ff}
.ll-msg {color:#3a4565}

/* ── INFO / WARN / OK BOXES ── */
.info-box{background:rgba(77,124,254,0.06);border:1px solid rgba(77,124,254,0.15);border-radius:10px;padding:14px 18px;font-family:'JetBrains Mono',monospace;font-size:0.67rem;color:#4d7cfe;line-height:1.8;margin:8px 0}
.warn-box{background:rgba(255,159,67,0.06);border:1px solid rgba(255,159,67,0.15);border-radius:10px;padding:14px 18px;font-family:'JetBrains Mono',monospace;font-size:0.67rem;color:#ff9f43;line-height:1.8;margin:8px 0}
.ok-box  {background:rgba(0,229,160,0.06);border:1px solid rgba(0,229,160,0.15);border-radius:10px;padding:14px 18px;font-family:'JetBrains Mono',monospace;font-size:0.67rem;color:#00e5a0;line-height:1.8;margin:8px 0}

/* ── BRAND ── */
.brand-wrap{padding:20px 0 4px;text-align:center}
.brand-hex{font-size:1.4rem;filter:drop-shadow(0 0 8px rgba(77,124,254,0.6));margin-bottom:4px}
.brand-name{
  font-family:'Orbitron',sans-serif;font-size:1.15rem;
  letter-spacing:6px;font-weight:900;
  background:linear-gradient(135deg,#4d7cfe,#00d4ff,#a78bfa);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
}
.brand-ver{font-family:'JetBrains Mono',monospace;font-size:0.52rem;color:#141a2e;letter-spacing:2px;margin-top:3px}
.sb-section{
  font-family:'JetBrains Mono',monospace;font-size:0.52rem;
  letter-spacing:3px;color:#141a2e;text-transform:uppercase;
  margin:16px 0 5px;padding-left:2px;
}

/* ── DIVIDERS ── */
.glow-divider{
  height:1px;margin:16px 0;
  background:linear-gradient(90deg,transparent,rgba(77,124,254,0.25),rgba(0,212,255,0.2),transparent);
}

/* ── FOOTER ── */
.app-footer{
  text-align:center;font-family:'JetBrains Mono',monospace;
  font-size:0.56rem;color:#0e1220;letter-spacing:1.5px;
  padding:20px 0 6px;border-top:1px solid rgba(255,255,255,0.03);margin-top:40px;
}

/* ── UPTIME INDICATOR ── */
.uptime-bar{
  background:rgba(6,8,18,0.9);border:1px solid rgba(255,255,255,0.04);
  border-radius:8px;padding:8px 14px;
  display:flex;align-items:center;gap:8px;
}
.uptime-label{font-family:'JetBrains Mono',monospace;font-size:0.58rem;color:#1e2840}

/* ── HEALTH ROW ITEMS ── */
.health-row{
  display:flex;gap:8px;flex-wrap:wrap;margin:10px 0;
}
.health-chip{
  background:rgba(8,10,22,0.95);border:1px solid rgba(255,255,255,0.055);
  border-radius:8px;padding:8px 14px;
  font-family:'JetBrains Mono',monospace;font-size:0.62rem;
  display:flex;align-items:center;gap:7px;white-space:nowrap;
  flex:1;min-width:120px;
}

/* ── SETTINGS CARD ── */
.settings-section{
  background:rgba(8,10,22,0.97);border:1px solid rgba(255,255,255,0.055);
  border-radius:14px;padding:22px 24px;margin-bottom:14px;
}
.settings-title{
  font-family:'Orbitron',sans-serif;font-size:0.9rem;letter-spacing:2px;
  color:#8090b8;margin-bottom:16px;font-weight:600;
  border-bottom:1px solid rgba(255,255,255,0.04);padding-bottom:12px;
}

/* ── SCROLLBAR for log ── */
.log-term::-webkit-scrollbar{width:2px}
.log-term::-webkit-scrollbar-thumb{background:#1a2040}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# DATA MODELS
# ═══════════════════════════════════════════════════════════════


@dataclass
class APIConfig:
    id: str
    name: str
    endpoint: str
    method: str
    api_key: str
    description: str
    status: str = "new"
    last_tested: str = ""
    response_ms: int = 0
    calls_total: int = 0
    errors_total: int = 0
    created_at: str = ""
    tags: str = ""
    rate_limit: int = 1000
    timeout_ms: int = 5000


@dataclass
class AgentState:
    id: str
    agent_type: str
    name: str
    icon: str
    color: str
    status: str = "idle"
    last_run: str = ""
    runs_total: int = 0
    errors_total: int = 0
    tasks_done: int = 0
    current_task: str = ""
    progress: float = 0.0
    uptime_s: float = 0.0
    started_at: str = ""
    avg_duration_s: float = 0.0
    queue_depth: int = 0


@dataclass
class Workflow:
    id: str
    name: str
    trigger: str
    agent: str
    api_target: str
    description: str
    active: bool = False
    runs_total: int = 0
    last_run: str = ""
    created_at: str = ""
    success_rate: float = 0.0
    avg_duration_s: float = 0.0
    next_run: str = ""


@dataclass
class LogEntry:
    ts: str
    level: str
    source: str
    message: str
    duration_ms: int = 0


@dataclass
class SystemSettings:
    theme: str = "dark_ultra"
    auto_retry: bool = True
    max_retries: int = 3
    log_level: str = "INFO"
    webhook_secret: str = ""
    rate_limit_global: int = 5000
    alert_email: str = ""
    timezone: str = "UTC"
    cache_ttl_s: int = 300

# ═══════════════════════════════════════════════════════════════
# SESSION STATE
# ═══════════════════════════════════════════════════════════════


def init_session():
    defaults = {
        "nav_page": "🏠  Dashboard",
        "api_configs": [], "agents": {}, "workflows": [], "logs": [],
        "total_requests": 0, "total_errors": 0, "total_workflows": 0, "total_agents_run": 0,
        "requests_history": [], "error_history": [], "agent_history": [], "wf_history": [],
        "latency_history": [], "throughput_history": [],
        "pipeline_stage": 0, "pipeline_status": "idle",
        "auto_running": False, "auto_speed": 2, "auto_tick": 0,
        "show_add_api": False, "show_add_workflow": False,
        "settings": SystemSettings(),
        "uptime_start": _ts(),
        "last_alert": ""
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
    if not st.session_state.agents:
        for key, meta in AGENT_TYPES.items():
            ag = AgentState(
                id=key, agent_type=key, name=meta["name"], icon=meta["icon"], color=meta["color"])
            st.session_state.agents[key] = ag
    if not st.session_state.api_configs:
        _seed_apis()
    if not st.session_state.workflows:
        _seed_workflows()


def _seed_apis():
    s = [
        APIConfig(id=_uid(), name="Stripe Payments", endpoint="https://api.stripe.com/v1/charges",
                  method="POST", api_key="sk_live_****", description="Process card payments",
                  status="connected", created_at=_ts(), calls_total=1842, response_ms=198, tags="payments,billing"),
        APIConfig(id=_uid(), name="OpenAI GPT-4", endpoint="https://api.openai.com/v1/chat/completions",
                  method="POST", api_key="sk-proj-****", description="LLM inference & completions",
                  status="connected", created_at=_ts(), calls_total=976, response_ms=1240, tags="ai,nlp"),
        APIConfig(id=_uid(), name="Slack Webhooks", endpoint="https://slack.com/api/chat.postMessage",
                  method="POST", api_key="xoxb-****", description="Team notifications",
                  status="connected", created_at=_ts(), calls_total=534, response_ms=172, tags="comms"),
        APIConfig(id=_uid(), name="Analytics V2", endpoint="https://analytics.internal.io/v2/events",
                  method="GET", api_key="anlt-****", description="Fetch analytics events",
                  status="error", created_at=_ts(), calls_total=88, errors_total=22, response_ms=0, tags="analytics"),
        APIConfig(id=_uid(), name="SendGrid Mail", endpoint="https://api.sendgrid.com/v3/mail/send",
                  method="POST", api_key="SG.****", description="Transactional email delivery",
                  status="connected", created_at=_ts(), calls_total=2310, response_ms=145, tags="email,comms"),
    ]
    st.session_state.api_configs = s


def _seed_workflows():
    wfs = [
        Workflow(id=_uid(), name="Data Ingestion Pipeline", trigger="Upload Data",
                 agent="Data Agent", api_target="Analytics API",
                 description="Auto-process & validate uploaded datasets",
                 active=True, runs_total=48, last_run=_ts(), success_rate=97.9,
                 avg_duration_s=14.2, created_at=_ts()),
        Workflow(id=_uid(), name="Social Media Scheduler", trigger="Schedule (Cron)",
                 agent="Social Agent", api_target="Slack API",
                 description="Automated posts every 6h across channels",
                 active=True, runs_total=36, last_run=_ts(), success_rate=100.0,
                 avg_duration_s=3.8, created_at=_ts()),
        Workflow(id=_uid(), name="ML Inference Pipeline", trigger="API Webhook",
                 agent="ML Pipeline", api_target="ML Model API",
                 description="Real-time ML predictions on incoming data",
                 active=True, runs_total=19, last_run=_ts(), success_rate=89.5,
                 avg_duration_s=28.6, created_at=_ts()),
        Workflow(id=_uid(), name="Email Campaign Blast", trigger="Manual Trigger",
                 agent="Notification Agent", api_target="Notification API",
                 description="Batch send personalised campaign emails",
                 active=False, runs_total=12, last_run=_ts(), success_rate=91.7,
                 avg_duration_s=44.1, created_at=_ts()),
    ]
    st.session_state.workflows = wfs

# ═══════════════════════════════════════════════════════════════
# UTILS
# ═══════════════════════════════════════════════════════════════


def _ts() -> str: return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
def _ts_short() -> str: return datetime.now().strftime("%H:%M:%S.%f")[:-3]
def _uid() -> str: return uuid.uuid4().hex[:10].upper()


def add_log(source: str, message: str, level: str = "INFO", duration_ms: int = 0):
    e = LogEntry(ts=_ts_short(), level=level, source=source,
                 message=message, duration_ms=duration_ms)
    st.session_state.logs.insert(0, e)
    if len(st.session_state.logs) > 300:
        st.session_state.logs = st.session_state.logs[:300]


def _push_history(key: str, value: float, max_len: int = 60):
    h = st.session_state.get(key, [])
    h.append(value)
    if len(h) > max_len:
        h = h[-max_len:]
    st.session_state[key] = h


# ═══════════════════════════════════════════════════════════════
# AGENT ENGINE
# ═══════════════════════════════════════════════════════════════
AGENT_TASKS = {
    "data_processor": ["Reading source CSV", "Parsing JSON schema", "Cleaning nulls", "Normalising columns", "Running aggregations", "Writing to data lake", "Validating output", "Committing to DB"],
    "social_media":  ["Fetching post queue", "Generating captions", "Resizing assets", "Scheduling posts", "Publishing Twitter/X", "Posting LinkedIn", "Updating tracker", "Confirming delivery"],
    "analytics":     ["Querying warehouse", "Computing KPIs", "Building funnel", "Cohort analysis", "Generating charts", "Exporting PDF", "Sending dashboard", "Archiving results"],
    "notification":  ["Loading subscribers", "Composing template", "Personalising content", "Sending email batch", "Triggering Slack", "Logging delivery", "Updating opt-outs", "Confirming delivery"],
    "scraper":       ["Rotating proxies", "Parsing robots.txt", "Fetching target pages", "Extracting data", "Deduplicating records", "Storing to DB", "Generating report", "Triggering downstream"],
    "ml_pipeline":   ["Loading feature store", "Feature engineering", "Loading checkpoint", "Batch inference", "Computing confidence", "Post-processing", "Writing predictions", "Anomaly check"],
}


def start_agent(agent_id: str):
    ag = st.session_state.agents.get(agent_id)
    if not ag:
        return
    ag.status = "running"
    ag.started_at = _ts()
    ag.progress = 0.0
    ag.current_task = AGENT_TASKS[agent_id][0]
    ag.queue_depth = random.randint(1, 8)
    st.session_state.agents[agent_id] = ag
    add_log(f"Agent:{ag.name}", f"Started — {ag.current_task}", "SYS")
    st.session_state.total_agents_run += 1


def stop_agent(agent_id: str):
    ag = st.session_state.agents.get(agent_id)
    if not ag:
        return
    ag.status = "idle"
    ag.progress = 0.0
    ag.current_task = ""
    st.session_state.agents[agent_id] = ag
    add_log(f"Agent:{ag.name}", "Stopped by user", "WARN")


def tick_agents():
    for aid, ag in st.session_state.agents.items():
        if ag.status != "running":
            continue
        tasks = AGENT_TASKS[aid]
        n = len(tasks)
        ag.progress = min(1.0, ag.progress+random.uniform(0.035, 0.1))
        ag.current_task = tasks[min(int(ag.progress*n), n-1)]
        if ag.progress >= 1.0:
            ag.status = "idle"
            ag.progress = 0.0
            ag.runs_total += 1
            ag.tasks_done += n
            ag.last_run = _ts()
            ag.current_task = ""
            ag.avg_duration_s = round(random.uniform(4, 32), 1)
            add_log(f"Agent:{ag.name}", f"Completed — {n} tasks", "OK",
                    duration_ms=random.randint(2000, 18000))
        st.session_state.agents[aid] = ag

# ═══════════════════════════════════════════════════════════════
# API ENGINE
# ═══════════════════════════════════════════════════════════════


def test_api(api: APIConfig) -> dict:
    import time as t
    t.sleep(random.uniform(0.08, 0.3))
    if api.status == "error" or "invalid" in api.api_key.lower():
        return {"status": "error", "code": 401, "ms": 0, "body": {"error": "Unauthorized — check your API key"}}
    # 2% simulated transient failure (realistic but rare)
    if random.random() < 0.02:
        codes = [(500, "Internal Server Error"),
                 (503, "Service Unavailable"), (429, "Rate Limit Exceeded")]
        code, msg = random.choice(codes)
        return {"status": "error", "code": code, "ms": random.randint(50, 200),
                "body": {"error": msg, "note": "Simulated transient failure — retry to confirm"}}
    ms = random.randint(60, 480)
    return {"status": "ok", "code": random.choice([200, 200, 200, 200, 201]), "ms": ms,
            "body": {"status": "ok", "id": _uid(), "ts": _ts(), "latency_ms": ms}}


def simulate_api_calls():
    active = [a for a in st.session_state.api_configs if a.status == "connected"]
    if not active:
        return
    for api in random.sample(active, min(2, len(active))):
        n = random.randint(1, 5)
        api.calls_total += n
        st.session_state.total_requests += n
        api.response_ms = random.randint(70, 700)
        if random.random() < 0.04:
            api.errors_total += 1
            st.session_state.total_errors += 1
            add_log(f"API:{api.name[:14]}", "HTTP 429 rate limit hit", "WARN")

# ═══════════════════════════════════════════════════════════════
# WORKFLOW ENGINE
# ═══════════════════════════════════════════════════════════════


def run_workflow(wf: Workflow):
    wf.runs_total += 1
    wf.last_run = _ts()
    ok = random.random() > 0.07
    wf.success_rate = round(
        (wf.success_rate*(wf.runs_total-1)+(100 if ok else 0))/wf.runs_total, 1)
    wf.avg_duration_s = round(random.uniform(2, 45), 1)
    for i, w in enumerate(st.session_state.workflows):
        if w.id == wf.id:
            st.session_state.workflows[i] = wf
            break
    add_log(f"WF:{wf.name[:16]}", f"{'✓ Completed' if ok else '✗ Failed'} — {wf.trigger}→{wf.agent}",
            "OK" if ok else "ERROR", duration_ms=int(wf.avg_duration_s*1000))
    st.session_state.total_workflows += 1


def auto_run_workflows():
    active = [w for w in st.session_state.workflows if w.active]
    if not active:
        return
    if random.random() < 0.3:
        run_workflow(random.choice(active))


# ═══════════════════════════════════════════════════════════════
# PIPELINE
# ═══════════════════════════════════════════════════════════════
PIPELINE_NODES = [
    ("📥", "Trigger"), ("🔐", "Auth"), ("⚡", "Rate Limit"), ("🔀", "Route"),
    ("🧠", "AI Agent"), ("📡", "API Call"), ("📊", "Analytics"), ("📬", "Notify"),
]


def render_pipeline():
    stage = st.session_state.pipeline_stage
    status = st.session_state.pipeline_status

    def ncls(i):
        if status == "error" and i == stage:
            return "n-err"
        if i < stage:
            return "n-done"
        if i == stage and status == "running":
            return "n-active"
        return ""

    def wcls(i):
        if i < stage-1:
            return "w-done"
        if i == stage-1 and status == "running":
            return "w-active"
        return ""
    html = ""
    for i, (icon, name) in enumerate(PIPELINE_NODES):
        html += f'<div class="pd-node {ncls(i)}"><div class="pd-icon">{icon}</div><div class="pd-name">{name}</div></div>'
        if i < len(PIPELINE_NODES)-1:
            html += f'<div class="pd-wire {wcls(i)}"></div>'
    step_pct = int((stage/len(PIPELINE_NODES))*100)
    st.markdown(f"""
    <div class="pipeline-wrap">
      <div class="pd-label">⬡&nbsp;&nbsp;LIVE AUTOMATION PIPELINE — REAL-TIME EXECUTION TRACE</div>
      <div class="pd-row">{html}</div>
      <div style="margin-top:16px;display:flex;align-items:center;gap:12px">
        <div style="flex:1;height:3px;background:rgba(255,255,255,0.04);border-radius:3px;overflow:hidden">
          <div style="height:100%;width:{step_pct}%;background:linear-gradient(90deg,#4d7cfe,#00d4ff,#a78bfa);
            border-radius:3px;box-shadow:0 0 10px rgba(77,124,254,0.5);transition:width 0.4s ease"></div>
        </div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:0.58rem;color:#2a3555;white-space:nowrap">{step_pct}% · STAGE {stage}/{len(PIPELINE_NODES)}</div>
      </div>
    </div>""", unsafe_allow_html=True)


def tick_pipeline():
    if st.session_state.pipeline_status == "running":
        st.session_state.pipeline_stage += 1
        if st.session_state.pipeline_stage >= len(PIPELINE_NODES):
            st.session_state.pipeline_stage = 0
            st.session_state.pipeline_status = "idle"
            add_log("Pipeline", "End-to-end execution completed", "OK")
    elif random.random() < 0.14:
        st.session_state.pipeline_status = "running"
        st.session_state.pipeline_stage = 0
        add_log("Pipeline", "New execution triggered", "SYS")


# ═══════════════════════════════════════════════════════════════
# CHARTS
# ═══════════════════════════════════════════════════════════════
_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="JetBrains Mono", size=9, color="#2a3555"),
    margin=dict(l=8, r=8, t=32, b=8),
    legend=dict(bgcolor="rgba(8,10,22,0.9)", bordercolor="rgba(255,255,255,0.05)",
                borderwidth=1, font=dict(size=8)),
    xaxis=dict(gridcolor="rgba(255,255,255,0.03)", linecolor="rgba(255,255,255,0.03)",
               tickfont=dict(size=7), showgrid=True, zeroline=False),
    yaxis=dict(gridcolor="rgba(255,255,255,0.03)", linecolor="rgba(255,255,255,0.03)",
               tickfont=dict(size=7), zeroline=False),
)
_T = lambda text, color="#2a3555": dict(text=text, font=dict(
    size=10, color=color, family="JetBrains Mono"), x=0.0, xanchor="left")


def _fig(h=220): return {**_LAYOUT, "height": h}


def chart_requests():
    hist = st.session_state.requests_history[-50:] or [0]*20
    err = st.session_state.error_history[-50:] or [0]*20
    x = list(range(len(hist)))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=hist, name="Requests", fill="tozeroy", mode="lines",
                             line=dict(color="#4d7cfe", width=2), fillcolor="rgba(77,124,254,0.08)",
                             hovertemplate="%{y} req<extra></extra>"))
    fig.add_trace(go.Scatter(x=x, y=err, name="Errors", fill="tozeroy", mode="lines",
                             line=dict(color="#ff4d6a", width=1.5), fillcolor="rgba(255,77,106,0.06)",
                             hovertemplate="%{y} err<extra></extra>"))
    fig.update_layout(
        **{**_fig(), "title": _T("API Request Volume"), "showlegend": True})
    return fig


def chart_agent_bars():
    agents = list(st.session_state.agents.values())
    names = [a.name for a in agents]
    runs = [a.runs_total for a in agents]
    errs = [a.errors_total for a in agents]
    cols = [a.color for a in agents]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=names, y=runs, name="Runs",
                         marker=dict(color=cols, opacity=0.85,
                                     line=dict(width=0)),
                         hovertemplate="%{y} runs<extra></extra>"))
    fig.add_trace(go.Bar(x=names, y=errs, name="Errors",
                         marker=dict(color="#ff4d6a", opacity=0.5,
                                     line=dict(width=0)),
                         hovertemplate="%{y} errors<extra></extra>"))
    fig.update_layout(
        **{**_fig(), "title": _T("Agent Executions"), "barmode": "overlay"})
    return fig


def chart_donut_success():
    ok = max(0, st.session_state.total_requests-st.session_state.total_errors)
    err = st.session_state.total_errors
    if ok+err == 0:
        ok = 1
    pct = ok/(ok+err)*100
    col = "#00e5a0" if pct >= 95 else "#ff9f43" if pct >= 85 else "#ff4d6a"
    fig = go.Figure(go.Pie(labels=["Success", "Error"], values=[ok, err], hole=0.68,
                           marker=dict(colors=[col, "#ff4d6a"], line=dict(width=0)), textinfo="none",
                           hovertemplate="%{label}: %{value}<extra></extra>"))
    fig.add_annotation(text=f"{pct:.1f}%", x=0.5, y=0.55, showarrow=False,
                       font=dict(size=20, color=col, family="Orbitron"))
    fig.add_annotation(text="success", x=0.5, y=0.38, showarrow=False,
                       font=dict(size=8, color="#1e2840", family="JetBrains Mono"))
    fig.update_layout(
        **{**_fig(), "title": _T("Success Rate"), "showlegend": False})
    return fig


def chart_latency():
    apis = [a for a in st.session_state.api_configs if a.status ==
            "connected" and a.response_ms > 0]
    if not apis:
        return go.Figure()
    names = [a.name[:15]+"…" if len(a.name) > 15 else a.name for a in apis]
    ms = [a.response_ms for a in apis]
    cols = ["#00e5a0" if m < 200 else "#ff9f43" if m <
            500 else "#ff4d6a" for m in ms]
    fig = go.Figure(go.Bar(x=names, y=ms, marker=dict(color=cols, opacity=0.85, line=dict(width=0)),
                           hovertemplate="%{y}ms<extra></extra>"))
    fig.update_layout(**{**_fig(), "title": _T("API Latency (ms)")})
    return fig


def chart_workflow_bars():
    wfs = st.session_state.workflows
    if not wfs:
        return go.Figure()
    names = [w.name[:20]+"…" if len(w.name) > 20 else w.name for w in wfs]
    runs = [w.runs_total for w in wfs]
    rates = [w.success_rate for w in wfs]
    cols = ["#00e5a0" if r >= 95 else "#ff9f43" if r >=
            80 else "#ff4d6a" for r in rates]
    fig = go.Figure(go.Bar(y=names, x=runs, orientation="h",
                           marker=dict(color=cols, opacity=0.85,
                                       line=dict(width=0)),
                           hovertemplate="%{x} runs<extra></extra>"))
    fig.update_layout(**{**_fig(), "title": _T("Workflow Executions")})
    return fig


def chart_heatmap():
    rng = random.Random(99)
    data = [[rng.randint(0, 120) for _ in range(24)] for _ in range(7)]
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    hrs = [f"{h:02d}h" for h in range(24)]
    fig = go.Figure(go.Heatmap(z=data, x=hrs, y=days, showscale=False,
                               colorscale=[[0, "#030612"], [
                                   0.4, "#0d1e50"], [1, "#4d7cfe"]],
                               hovertemplate="Day: %{y}<br>Hour: %{x}<br>Calls: %{z}<extra></extra>"))
    fig.update_layout(**{**_fig(), "title": _T("Traffic Heatmap (7d)")})
    return fig


def chart_provider_pie():
    apis = st.session_state.api_configs
    if not apis:
        return go.Figure()
    colors = ["#4d7cfe", "#00e5a0", "#ff9f43", "#a78bfa", "#00d4ff", "#ff4d6a"]
    fig = go.Figure(go.Pie(
        labels=[a.name[:16] for a in apis], values=[max(1, a.calls_total) for a in apis],
        hole=0.55, marker=dict(colors=colors[:len(apis)], line=dict(width=0)), textinfo="none",
        hovertemplate="%{label}: %{value} calls<extra></extra>"))
    fig.update_layout(
        **{**_fig(), "title": _T("API Call Distribution"), "showlegend": True})
    return fig


def chart_throughput_gauge(val: float, max_val: float = 10000, label: str = "Throughput"):
    pct = min(1.0, val/max_val)
    col = "#00e5a0" if pct < 0.6 else "#ff9f43" if pct < 0.85 else "#ff4d6a"
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=val,
        number=dict(font=dict(family="Orbitron", size=24, color=col)),
        gauge=dict(
            axis=dict(range=[0, max_val], tickfont=dict(size=7, family="JetBrains Mono"),
                      tickcolor="#1e2840", tickwidth=1),
            bar=dict(color=col, thickness=0.25),
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(255,255,255,0.05)", borderwidth=1,
            steps=[dict(range=[0, max_val*0.6], color="rgba(0,229,160,0.04)"),
                   dict(range=[max_val*0.6, max_val*0.85],
                        color="rgba(255,159,67,0.04)"),
                   dict(range=[max_val*0.85, max_val], color="rgba(255,77,106,0.04)")],
            threshold=dict(line=dict(color="#ff4d6a", width=2),
                           thickness=0.7, value=max_val*0.9),
        ),
        title=dict(text=label, font=dict(
            family="JetBrains Mono", size=9, color="#2a3555")),
        domain=dict(x=[0, 1], y=[0, 1]),
    ))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=16, r=16, t=40, b=16), height=200,
                      font=dict(family="JetBrains Mono", color="#2a3555"))
    return fig


def chart_sparkline(data: list, color: str = "#4d7cfe", h: int = 60) -> go.Figure:
    if not data:
        data = [0]*10
    fig = go.Figure(go.Scatter(y=data, mode="lines", line=dict(color=color, width=1.5),
                               fill="tozeroy", fillcolor=color.replace("#", "rgba(").replace("fe", "254,0.08)").replace("a0", "160,0.08)") if "#" in color else "rgba(77,124,254,0.08)"))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=0, r=0, t=0, b=0), height=h,
                      xaxis=dict(showgrid=False,
                                 showticklabels=False, zeroline=False),
                      yaxis=dict(showgrid=False, showticklabels=False, zeroline=False))
    return fig


def chart_error_trend():
    err = st.session_state.error_history[-40:] or [0]*20
    x = list(range(len(err)))
    fig = go.Figure(go.Scatter(x=x, y=err, fill="tozeroy", mode="lines",
                               line=dict(color="#ff4d6a", width=2), fillcolor="rgba(255,77,106,0.08)"))
    fig.update_layout(**{**_fig(), "title": _T("Error Rate Trend")})
    return fig

# ═══════════════════════════════════════════════════════════════
# LOG RENDERER
# ═══════════════════════════════════════════════════════════════


def render_logs(limit: int = 50):
    level_css = {"INFO": "ll-info", "OK": "ll-ok", "WARN": "ll-warn",
                 "ERROR": "ll-err", "DEBUG": "ll-dbg", "SYS": "ll-sys"}
    level_icon = {"INFO": "›", "OK": "✓", "WARN": "⚠",
                  "ERROR": "✗", "DEBUG": "·", "SYS": "⬡"}
    html = ""
    for e in st.session_state.logs[:limit]:
        css = level_css.get(e.level, "ll-info")
        icon = level_icon.get(e.level, "›")
        dur = f' <span style="color:#141a2e">{e.duration_ms}ms</span>' if e.duration_ms else ""
        html += (f'<div style="display:flex;gap:10px;align-items:baseline;border-bottom:1px solid rgba(255,255,255,0.015);padding:2px 0">'
                 f'<span class="ll-ts">{e.ts}</span>'
                 f'<span class="{css}" style="min-width:48px;font-size:0.62rem">{icon} {e.level}</span>'
                 f'<span style="color:#141a2e;min-width:100px;font-size:0.6rem;flex-shrink:0">[{e.source[:13]}]</span>'
                 f'<span class="ll-msg" style="font-size:0.65rem">{e.message}</span>{dur}'
                 f'</div>')
    if not html:
        html = '<span class="ll-ts">— waiting for events — start auto-runner to see live stream —</span>'
    st.markdown(
        f'<div class="log-term"><div class="log-term-inner">{html}</div></div>', unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# TICKER BAR
# ═══════════════════════════════════════════════════════════════


def render_ticker():
    S = st.session_state
    running_n = sum(1 for a in S.agents.values() if a.status == "running")
    active_wf = sum(1 for w in S.workflows if w.active)
    connected = sum(1 for a in S.api_configs if a.status == "connected")
    req = S.total_requests
    err = S.total_errors
    pct = max(0, req-err)/max(1, req)*100
    dot_class = "dot-green" if S.auto_running else "dot-red"
    dot_txt = "LIVE" if S.auto_running else "PAUSED"
    ticker_col = "#00e5a0" if S.auto_running else "#ff4d6a"
    st.markdown(f"""
    <div class="ticker-bar">
      <div class="ticker-item">
        <span class="ticker-dot {dot_class}"></span>
        <span class="ticker-label">Status</span>
        <span class="ticker-val" style="color:{ticker_col}">{dot_txt}</span>
      </div>
      <div class="ticker-item">
        <span class="ticker-label">Requests</span>
        <span class="ticker-val t-blue">{req:,}</span>
      </div>
      <div class="ticker-item">
        <span class="ticker-label">Success Rate</span>
        <span class="ticker-val t-green">{pct:.1f}%</span>
      </div>
      <div class="ticker-item">
        <span class="ticker-label">Errors</span>
        <span class="ticker-val t-red">{err:,}</span>
      </div>
      <div class="ticker-item">
        <span class="ticker-label">Agents Running</span>
        <span class="ticker-val t-purple">{running_n}/{len(S.agents)}</span>
      </div>
      <div class="ticker-item">
        <span class="ticker-label">Active Workflows</span>
        <span class="ticker-val t-orange">{active_wf}</span>
      </div>
      <div class="ticker-item">
        <span class="ticker-label">APIs Live</span>
        <span class="ticker-val t-cyan">{connected}/{len(S.api_configs)}</span>
      </div>
      <div class="ticker-item">
        <span class="ticker-label">Tick</span>
        <span class="ticker-val t-blue">#{S.auto_tick:,}</span>
      </div>
    </div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# PAGES
# ═══════════════════════════════════════════════════════════════

# ─── DASHBOARD ────────────────────────────────────────────────


def page_dashboard():
    S = st.session_state
    connected = sum(1 for a in S.api_configs if a.status == "connected")
    running_n = sum(1 for a in S.agents.values() if a.status == "running")
    active_wf = sum(1 for w in S.workflows if w.active)
    total_tasks = sum(a.tasks_done for a in S.agents.values())
    success_pct = max(0, S.total_requests-S.total_errors) / \
        max(1, S.total_requests)*100

    st.markdown("""
    <div class="page-header">
      <div>
        <div class="page-title">Mission Control</div>
        <div class="page-subtitle">Real-time automation command center · API gateway integration</div>
      </div>
    </div>""", unsafe_allow_html=True)

    render_ticker()

    # ── KPI METRICS
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("⚡ API Calls",   f"{S.total_requests:,}",
              f"{connected}/{len(S.api_configs)} live")
    c2.metric("✅ Success",     f"{success_pct:.1f}%",
              f"{S.total_errors} errors")
    c3.metric("🤖 Agent Runs",
              f"{S.total_agents_run:,}", f"{running_n} running")
    c4.metric("⚙️ Workflows",
              f"{S.total_workflows:,}", f"{active_wf} active")
    c5.metric("📋 Tasks Done",  f"{total_tasks:,}",       "all agents")
    c6.metric(
        "🔌 APIs",        f"{len(S.api_configs)}",  f"{connected} healthy")

    st.markdown('<div class="glow-divider"></div>', unsafe_allow_html=True)

    # ── PIPELINE
    render_pipeline()

    # ── GAUGE ROW
    st.markdown('<div class="sec-lbl">SYSTEM HEALTH GAUGES</div>',
                unsafe_allow_html=True)
    g1, g2, g3 = st.columns(3)
    rph = sum(
        st.session_state.requests_history[-10:]) if st.session_state.requests_history else 0
    with g1:
        st.plotly_chart(chart_throughput_gauge(rph, 300, "Req / 10 ticks"),
                        use_container_width=True, config={"displayModeBar": False})
    with g2:
        st.plotly_chart(chart_throughput_gauge(float(running_n), float(len(
            S.agents)), "Agents Active"), use_container_width=True, config={"displayModeBar": False})
    api_avg_ms = sum(
        a.response_ms for a in S.api_configs if a.status == "connected")/max(1, connected)
    with g3:
        st.plotly_chart(chart_throughput_gauge(api_avg_ms, 1000, "Avg API Latency ms"),
                        use_container_width=True, config={"displayModeBar": False})

    # ── CHARTS ROW 1
    st.markdown('<div class="sec-lbl">LIVE METRICS</div>',
                unsafe_allow_html=True)
    r1c1, r1c2, r1c3 = st.columns(3)
    with r1c1:
        st.plotly_chart(chart_requests(), use_container_width=True,
                        config={"displayModeBar": False})
    with r1c2:
        st.plotly_chart(chart_agent_bars(), use_container_width=True, config={
                        "displayModeBar": False})
    with r1c3:
        st.plotly_chart(chart_donut_success(), use_container_width=True, config={
                        "displayModeBar": False})

    # ── CHARTS ROW 2
    r2c1, r2c2, r2c3 = st.columns(3)
    with r2c1:
        st.plotly_chart(chart_workflow_bars(), use_container_width=True, config={
                        "displayModeBar": False})
    with r2c2:
        st.plotly_chart(chart_heatmap(), use_container_width=True,
                        config={"displayModeBar": False})
    with r2c3:
        st.plotly_chart(chart_provider_pie(), use_container_width=True, config={
                        "displayModeBar": False})

    # ── AGENTS
    st.markdown('<div class="sec-lbl">AGENT STATUS</div>',
                unsafe_allow_html=True)
    agent_list = list(S.agents.values())
    for i in range(0, len(agent_list), 3):
        trio = agent_list[i:i+3]
        cols = st.columns(3, gap="medium")
        for col, ag in zip(cols, trio):
            with col:
                is_run = ag.status == "running"
                pct = int(ag.progress*100) if is_run else 0
                st_col = "#00e5a0" if is_run else "#3a4565"
                st_lbl = "● RUNNING" if is_run else "○ IDLE"
                top_c = ag.color if is_run else "rgba(255,255,255,0.04)"
                lr = ag.last_run[11:19] if ag.last_run else "—"
                task_html = ""
                if ag.current_task:
                    task_html = (f'<div style="margin:10px 0 0;padding:7px 12px;background:rgba(77,124,254,0.06);'
                                 f'border-left:2px solid {ag.color};border-radius:0 6px 6px 0">'
                                 f'<div style="font-family:JetBrains Mono,monospace;font-size:0.6rem;color:{ag.color};'
                                 f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis">▸ {ag.current_task}</div></div>')
                prog_html = ""
                if is_run:
                    prog_html = (f'<div style="margin-top:10px">'
                                 f'<div style="display:flex;justify-content:space-between;font-family:JetBrains Mono,monospace;'
                                 f'font-size:0.55rem;color:#1e2840;margin-bottom:5px"><span>PROGRESS</span><span>{pct}%</span></div>'
                                 f'<div style="height:4px;background:rgba(255,255,255,0.04);border-radius:4px;overflow:hidden">'
                                 f'<div style="height:100%;width:{pct}%;background:{ag.color};border-radius:4px;'
                                 f'box-shadow:0 0 8px {ag.color}88"></div></div></div>')
                st.markdown(
                    f'<div class="agent-card-wrap {"running" if is_run else ""}">'
                    f'<div style="position:absolute;top:0;left:0;right:0;height:3px;background:{top_c}"></div>'
                    f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px">'
                    f'<div style="display:flex;align-items:center;gap:10px">'
                    f'<div style="font-size:1.6rem;line-height:1">{ag.icon}</div>'
                    f'<div><div style="font-size:0.92rem;font-weight:700;color:#e4e8f8">{ag.name}</div>'
                    f'<div style="font-family:JetBrains Mono,monospace;font-size:0.55rem;color:#1e2840;margin-top:2px">{ag.agent_type.upper()}</div></div></div>'
                    f'<div class="badge {"badge-green" if is_run else "badge-grey"}">{st_lbl}</div></div>'
                    f'<div class="stat-block"><div class="stat-cell"><div class="stat-num" style="color:#4d7cfe">{ag.runs_total}</div><div class="stat-lbl">runs</div></div>'
                    f'<div class="stat-cell"><div class="stat-num" style="color:#00e5a0">{ag.tasks_done}</div><div class="stat-lbl">tasks</div></div>'
                    f'<div class="stat-cell"><div class="stat-num" style="color:#3a4565;font-size:0.8rem">{lr}</div><div class="stat-lbl">last run</div></div></div>'
                    f'{task_html}{prog_html}</div>', unsafe_allow_html=True)
                lbl = "⏹ Stop" if is_run else "▶ Start"
                if st.button(lbl, key=f"d_toggle_{ag.id}", use_container_width=True):
                    stop_agent(ag.id) if is_run else start_agent(ag.id)
                    st.rerun()
        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

    # ── LOGS + API STATUS
    st.markdown('<div class="sec-lbl">LIVE SYSTEM FEED</div>',
                unsafe_allow_html=True)
    lc, ac = st.columns([3, 2], gap="large")
    with lc:
        st.markdown('<div style="font-family:JetBrains Mono,monospace;font-size:0.58rem;letter-spacing:2px;color:#1e2840;margin-bottom:8px">RECENT EVENTS</div>', unsafe_allow_html=True)
        render_logs(limit=14)
    with ac:
        st.markdown('<div style="font-family:JetBrains Mono,monospace;font-size:0.58rem;letter-spacing:2px;color:#1e2840;margin-bottom:8px">API HEALTH</div>', unsafe_allow_html=True)
        for api in S.api_configs:
            dot = {"connected": "#00e5a0", "error": "#ff4d6a",
                   "new": "#ff9f43"}.get(api.status, "#3a4565")
            anim = ';animation:pulse 1.5s infinite' if api.status == "connected" else ""
            badge_t = {"connected": "● LIVE", "error": "✗ DOWN",
                       "new": "◎ NEW"}.get(api.status, "?")
            badge_c = {"connected": "t-green", "error": "t-red",
                       "new": "t-orange"}.get(api.status, "t-cyan")
            st.markdown(
                f'<div class="api-row {api.status}">'
                f'<div style="width:8px;height:8px;border-radius:50%;flex-shrink:0;background:{dot};box-shadow:0 0 6px {dot}{anim}"></div>'
                f'<div style="flex:1;min-width:0">'
                f'<div style="font-size:0.88rem;font-weight:600;color:#c8d0e8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{api.name}</div>'
                f'<div style="font-family:JetBrains Mono,monospace;font-size:0.58rem;color:#1e2840;margin-top:2px">{api.calls_total:,} calls · {api.response_ms}ms</div>'
                f'</div>'
                f'<div class="ticker-val {badge_c}" style="font-family:JetBrains Mono,monospace;font-size:0.6rem;white-space:nowrap">{badge_t}</div>'
                f'</div>', unsafe_allow_html=True)


# ─── API GATEWAY ──────────────────────────────────────────────
def page_api_gateway():
    st.markdown("""
    <div class="page-header">
      <div><div class="page-title">API Gateway</div>
      <div class="page-subtitle">Register · Authenticate · Monitor · Test — Connected Endpoints</div></div>
    </div>""", unsafe_allow_html=True)
    S = st.session_state

    with st.expander("➕  Register New API Endpoint", expanded=S.show_add_api):
        fc1, fc2, fc3 = st.columns(3)
        a_name = fc1.text_input(
            "API Name", placeholder="Stripe Payments API", key="api_name_in")
        a_ep = fc2.text_input(
            "Endpoint URL", placeholder="https://api.example.com/v1/", key="api_ep_in")
        a_key = fc3.text_input(
            "API Key / Bearer Token", placeholder="sk-****", type="password", key="api_key_in")
        fc4, fc5, fc6 = st.columns(3)
        a_method = fc4.selectbox(
            "HTTP Method", ["POST", "GET", "PUT", "DELETE", "PATCH"], key="api_meth_in")
        a_desc = fc5.text_input(
            "Description", placeholder="What this API does", key="api_desc_in")
        a_tags = fc6.text_input(
            "Tags (comma-sep)", placeholder="payments,billing", key="api_tags_in")
        _, s_col = st.columns([5, 1])
        if s_col.button("💾 Save API", key="save_api_btn"):
            if a_name and a_ep:
                new_api = APIConfig(id=_uid(), name=a_name, endpoint=a_ep, method=a_method,
                                    api_key=a_key, description=a_desc, status="new", created_at=_ts(), tags=a_tags)
                S.api_configs.append(new_api)
                add_log("APIGateway", f"Registered: {a_name}", "OK")
                st.success(f"✓ API '{a_name}' registered.")
                st.rerun()
            else:
                st.error("Name and Endpoint are required.")

    st.markdown('<div class="sec-lbl">REGISTERED ENDPOINTS</div>',
                unsafe_allow_html=True)
    if not S.api_configs:
        st.markdown(
            '<div class="info-box">No APIs registered yet. Use the form above.</div>', unsafe_allow_html=True)
    else:
        for api in S.api_configs:
            bc = {"connected": "badge-green", "error": "badge-red",
                  "new": "badge-purple"}.get(api.status, "badge-orange")
            bt = {"connected": "● CONNECTED", "error": "✗ ERROR",
                  "new": "◎ NEW"}.get(api.status, "UNKNOWN")
            tags_html = ""
            if api.tags:
                tags_html = "".join(
                    f'<span style="background:rgba(77,124,254,0.08);border:1px solid rgba(77,124,254,0.15);border-radius:4px;padding:2px 8px;font-family:JetBrains Mono,monospace;font-size:0.58rem;color:#2a3555;margin-right:5px">{t.strip()}</span>' for t in api.tags.split(",") if t.strip())
            st.markdown(f"""
            <div class="api-row {'connected' if api.status=='connected' else 'error' if api.status=='error' else ''}">
              <span class="http-pill m-{api.method}">{api.method}</span>
              <div style="flex:1;min-width:0">
                <div style="font-weight:600;font-size:0.9rem;color:#c8d0e8">{api.name}</div>
                <div style="font-family:JetBrains Mono,monospace;font-size:0.6rem;color:#1e2840;margin:2px 0">{api.endpoint[:65]}{'…' if len(api.endpoint)>65 else ''}</div>
                <div style="margin-top:5px">{tags_html}</div>
              </div>
              <div style="text-align:right;font-family:JetBrains Mono,monospace;font-size:0.6rem;color:#1e2840">
                <div>{api.calls_total:,} calls</div>
                <div style="margin-top:2px">{api.response_ms}ms avg</div>
                <div style="margin-top:2px">{api.errors_total} err</div>
              </div>
              <span class="badge {bc}">{bt}</span>
            </div>""", unsafe_allow_html=True)
            tc, dc, _ = st.columns([1, 1, 5])
            with tc:
                if st.button("⚡ Test", key=f"test_{api.id}"):
                    with st.spinner(f"Testing {api.name}…"):
                        r = test_api(api)
                    api.last_tested = _ts()
                    if r["status"] == "ok":
                        api.status = "connected"
                        api.response_ms = r["ms"]
                        api.calls_total += 1
                        add_log(
                            "APIGateway", f"Test OK: {api.name} — {r['code']} {r['ms']}ms", "OK", duration_ms=r["ms"])
                        st.success(f"✓ {r['code']} · {r['ms']}ms")
                    else:
                        api.status = "error"
                        api.errors_total += 1
                        add_log(
                            "APIGateway", f"Test FAIL: {api.name} — {r['code']}", "ERROR")
                        note = r.get('body', {}).get('note', '')
                        st.error(
                            f"✗ {r['code']} · {r.get('body',{}).get('error','Unknown')} — {'Simulated transient fault, retry to confirm.' if note else 'Check API key / endpoint.'}")
                        st.warning(
                            '💡 This is a simulated test environment. Real 500s may need endpoint debugging.')
                    st.rerun()
            with dc:
                if st.button("🗑 Remove", key=f"del_{api.id}"):
                    S.api_configs = [
                        a for a in S.api_configs if a.id != api.id]
                    add_log("APIGateway", f"Removed: {api.name}", "WARN")
                    st.rerun()

    # Performance table
    st.markdown('<div class="sec-lbl">PERFORMANCE SUMMARY</div>',
                unsafe_allow_html=True)
    if S.api_configs:
        df = pd.DataFrame([{"Name": a.name, "Method": a.method, "Status": a.status.upper(),
                            "Calls": a.calls_total, "Errors": a.errors_total, "Latency(ms)": a.response_ms,
                           "Error Rate": f"{a.errors_total/max(1,a.calls_total)*100:.1f}%",
                            "Tags": a.tags, "Last Tested": a.last_tested or "—"} for a in S.api_configs])
        st.dataframe(df, use_container_width=True, height=220)

    cl, cr = st.columns(2)
    with cl:
        st.plotly_chart(chart_latency(), use_container_width=True,
                        config={"displayModeBar": False})
    with cr:
        st.plotly_chart(chart_provider_pie(), use_container_width=True, config={
                        "displayModeBar": False})


# ─── AI AGENTS ────────────────────────────────────────────────
def page_agents():
    st.markdown("""
    <div class="page-header">
      <div><div class="page-title">AI Agents</div>
      <div class="page-subtitle">Orchestrate · Monitor · Scale — Autonomous Automation Workforce</div></div>
    </div>""", unsafe_allow_html=True)
    S = st.session_state
    total_runs = sum(a.runs_total for a in S.agents.values())
    total_tasks = sum(a.tasks_done for a in S.agents.values())
    running_n = sum(1 for a in S.agents.values() if a.status == "running")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🤖 Agents",     str(len(S.agents)),    f"{running_n} running")
    c2.metric("⚡ Total Runs", f"{total_runs:,}",      "all time")
    c3.metric("✅ Tasks Done", f"{total_tasks:,}",     "all agents")
    c4.metric("🟢 Live Now",   str(running_n),         f"/ {len(S.agents)}")

    st.markdown('<div class="sec-lbl">BULK CONTROLS</div>',
                unsafe_allow_html=True)
    bc1, bc2, bc3, bc4 = st.columns([1, 1, 1, 4])
    with bc1:
        if st.button("▶ Start All", key="start_all", use_container_width=True):
            for aid in S.agents:
                start_agent(aid)
            st.rerun()
    with bc2:
        if st.button("⏹ Stop All", key="stop_all", use_container_width=True):
            for aid in S.agents:
                stop_agent(aid)
            st.rerun()
    with bc3:
        if st.button("🔄 Refresh", key="refresh_agents", use_container_width=True):
            st.rerun()

    st.markdown('<div class="sec-lbl">AGENT CONTROL PANEL</div>',
                unsafe_allow_html=True)
    agent_list = list(S.agents.values())
    for i in range(0, len(agent_list), 2):
        pair = agent_list[i:i+2]
        cols = st.columns(2, gap="large")
        for col, ag in zip(cols, pair):
            with col:
                is_run = ag.status == "running"
                pct = int(ag.progress*100) if is_run else 0
                lr = ag.last_run[11:19] if ag.last_run else "never"
                st_col = "#00e5a0" if is_run else "#3a4565"
                st_lbl = "● RUNNING" if is_run else "○ IDLE"
                top_c = ag.color if is_run else "rgba(255,255,255,0.04)"
                task_html = ""
                if ag.current_task:
                    task_html = (f'<div style="margin:12px 0 0;padding:9px 14px;background:rgba(77,124,254,0.06);'
                                 f'border-left:3px solid {ag.color};border-radius:0 8px 8px 0">'
                                 f'<div style="font-family:JetBrains Mono,monospace;font-size:0.65rem;color:{ag.color}">▸ {ag.current_task}</div></div>')
                prog_html = ""
                if is_run:
                    prog_html = (f'<div style="margin-top:14px">'
                                 f'<div style="display:flex;justify-content:space-between;font-family:JetBrains Mono,monospace;font-size:0.58rem;color:#1e2840;margin-bottom:6px"><span>PROGRESS</span><span>{pct}%</span></div>'
                                 f'<div style="height:5px;background:rgba(255,255,255,0.04);border-radius:5px;overflow:hidden">'
                                 f'<div style="height:100%;width:{pct}%;background:linear-gradient(90deg,{ag.color},{ag.color}99);border-radius:5px;box-shadow:0 0 10px {ag.color}66"></div></div>'
                                 f'<div style="font-family:JetBrains Mono,monospace;font-size:0.55rem;color:#1e2840;margin-top:5px">~{ag.avg_duration_s}s avg · {ag.queue_depth} queued</div></div>')
                st.markdown(
                    f'<div class="agent-card-wrap {"running" if is_run else ""}">'
                    f'<div style="position:absolute;top:0;left:0;right:0;height:3px;background:{top_c}"></div>'
                    f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:18px">'
                    f'<div style="display:flex;align-items:center;gap:14px">'
                    f'<div style="font-size:2rem;line-height:1">{ag.icon}</div>'
                    f'<div><div style="font-size:1.05rem;font-weight:700;color:#e4e8f8">{ag.name}</div>'
                    f'<div style="font-family:JetBrains Mono,monospace;font-size:0.58rem;color:#1e2840;margin-top:3px">{ag.agent_type.upper()}</div></div></div>'
                    f'<div class="badge {"badge-green" if is_run else "badge-grey"}">{st_lbl}</div></div>'
                    f'<div class="stat-block"><div class="stat-cell"><div class="stat-num" style="color:#4d7cfe">{ag.runs_total}</div><div class="stat-lbl">runs</div></div>'
                    f'<div class="stat-cell"><div class="stat-num" style="color:#00e5a0">{ag.tasks_done}</div><div class="stat-lbl">tasks</div></div>'
                    f'<div class="stat-cell"><div class="stat-num" style="color:#ff9f43">{ag.errors_total}</div><div class="stat-lbl">errors</div></div>'
                    f'<div class="stat-cell"><div class="stat-num" style="color:#3a4565;font-size:0.8rem">{lr}</div><div class="stat-lbl">last run</div></div></div>'
                    f'{task_html}{prog_html}</div>', unsafe_allow_html=True)
                btn_c1, btn_c2 = st.columns(2, gap="small")
                with btn_c1:
                    if st.button("⏹ Stop" if is_run else "▶ Start", key=f"pg_agent_{ag.id}", use_container_width=True):
                        stop_agent(ag.id) if is_run else start_agent(ag.id)
                        st.rerun()
                with btn_c2:
                    if st.button("↺ Reset", key=f"reset_{ag.id}", use_container_width=True):
                        S.agents[ag.id].runs_total = 0
                        S.agents[ag.id].tasks_done = 0
                        S.agents[ag.id].errors_total = 0
                        S.agents[ag.id].status = "idle"
                        S.agents[ag.id].progress = 0.0
                        add_log(f"Agent:{ag.name}",
                                "Stats reset by user", "WARN")
                        st.rerun()
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    st.markdown('<div class="sec-lbl">EXECUTION ANALYSIS</div>',
                unsafe_allow_html=True)
    tc, bc = st.columns(2)
    with tc:
        st.plotly_chart(chart_agent_bars(), use_container_width=True, config={
                        "displayModeBar": False})
    with bc:
        st.plotly_chart(chart_error_trend(), use_container_width=True, config={
                        "displayModeBar": False})


# ─── WORKFLOWS ────────────────────────────────────────────────
def page_workflows():
    st.markdown("""
    <div class="page-header">
      <div><div class="page-title">Workflows</div>
      <div class="page-subtitle">Build · Trigger · Monitor — Automated Pipeline Orchestration</div></div>
    </div>""", unsafe_allow_html=True)
    S = st.session_state

    with st.expander("➕  Create New Workflow", expanded=S.show_add_workflow):
        wf1, wf2, wf3 = st.columns(3)
        wf_name = wf1.text_input(
            "Workflow Name", placeholder="My Automation", key="wf_name_in")
        wf_trigger = wf2.selectbox(
            "Trigger", WORKFLOW_TRIGGERS, key="wf_trig_in")
        wf_agent = wf3.selectbox("Agent", WORKFLOW_ACTIONS, key="wf_agent_in")
        wf4, wf5, _ = st.columns(3)
        wf_api = wf4.selectbox("API Target", WORKFLOW_APIS, key="wf_api_in")
        wf_desc = wf5.text_input(
            "Description", placeholder="What this does", key="wf_desc_in")
        _, wf_col = st.columns([5, 1])
        if wf_col.button("💾 Save", key="save_wf_btn"):
            if wf_name:
                new_wf = Workflow(id=_uid(), name=wf_name, trigger=wf_trigger, agent=wf_agent,
                                  api_target=wf_api, description=wf_desc, active=True, created_at=_ts())
                S.workflows.append(new_wf)
                add_log("Workflow", f"Created: {wf_name}", "OK")
                st.success(f"✓ '{wf_name}' created.")
                st.rerun()
            else:
                st.error("Workflow name required.")

    st.markdown('<div class="sec-lbl">WORKFLOW REGISTRY</div>',
                unsafe_allow_html=True)

    # Summary chips
    total_runs = sum(w.runs_total for w in S.workflows)
    active_n = sum(1 for w in S.workflows if w.active)
    avg_sr = sum(w.success_rate for w in S.workflows)/max(1, len(S.workflows))
    st.markdown(f"""
    <div class="health-row">
      <div class="health-chip"><span style="color:#4d7cfe">⚡</span><span style="color:#2a3555">{len(S.workflows)} Total</span></div>
      <div class="health-chip"><span style="color:#00e5a0">●</span><span style="color:#2a3555">{active_n} Active</span></div>
      <div class="health-chip"><span style="color:#ff9f43">∑</span><span style="color:#2a3555">{total_runs} Runs</span></div>
      <div class="health-chip"><span style="color:#a78bfa">✓</span><span style="color:#2a3555">{avg_sr:.1f}% Avg Success</span></div>
    </div>""", unsafe_allow_html=True)

    if not S.workflows:
        st.markdown(
            '<div class="info-box">No workflows yet. Create one above.</div>', unsafe_allow_html=True)
    else:
        for wf in S.workflows:
            sr_c = "#00e5a0" if wf.success_rate >= 95 else "#ff9f43" if wf.success_rate >= 80 else "#ff4d6a"
            ab = f'<span class="badge badge-green">● ACTIVE</span>' if wf.active else '<span class="badge badge-grey">○ PAUSED</span>'
            st.markdown(f"""
            <div class="wf-card {'active' if wf.active else ''}">
              <div style="display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:10px">
                <div>
                  <div style="font-weight:700;font-size:0.95rem;color:#c8d0e8">{wf.name}</div>
                  <div style="font-family:JetBrains Mono,monospace;font-size:0.6rem;color:#1e2840;margin-top:3px">{wf.description}</div>
                </div>
                <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
                  <span style="font-family:JetBrains Mono,monospace;font-size:0.65rem;color:{sr_c};font-weight:700">{wf.success_rate:.1f}%</span>
                  <span style="font-family:JetBrains Mono,monospace;font-size:0.62rem;color:#1e2840">{wf.runs_total} runs · {wf.avg_duration_s}s avg</span>
                  {ab}
                </div>
              </div>
              <div class="wf-pipeline">
                <div class="wf-node">⚡ {wf.trigger}</div>
                <div class="wf-arrow">──▶</div>
                <div class="wf-node">🤖 {wf.agent}</div>
                <div class="wf-arrow">──▶</div>
                <div class="wf-node">📡 {wf.api_target}</div>
              </div>
              <div style="font-family:JetBrains Mono,monospace;font-size:0.56rem;color:#141a2e">
                Last: {wf.last_run[11:] if wf.last_run else '—'} &nbsp;·&nbsp; Created: {wf.created_at[:10] if wf.created_at else '—'}
              </div>
            </div>""", unsafe_allow_html=True)
            wc1, wc2, wc3, _ = st.columns([1, 1, 1, 4])
            with wc1:
                if st.button("▶ Run Now", key=f"run_wf_{wf.id}"):
                    run_workflow(wf)
                    st.rerun()
            with wc2:
                lbl = "⏸ Pause" if wf.active else "▶ Resume"
                if st.button(lbl, key=f"toggle_wf_{wf.id}"):
                    for i, w in enumerate(S.workflows):
                        if w.id == wf.id:
                            S.workflows[i].active = not wf.active
                            break
                    add_log(
                        "Workflow", f"{'Paused' if wf.active else 'Resumed'}: {wf.name}", "WARN")
                    st.rerun()
            with wc3:
                if st.button("🗑 Delete", key=f"del_wf_{wf.id}"):
                    S.workflows = [w for w in S.workflows if w.id != wf.id]
                    add_log("Workflow", f"Deleted: {wf.name}", "WARN")
                    st.rerun()

    st.markdown('<div class="sec-lbl">EXECUTION STATS</div>',
                unsafe_allow_html=True)
    wc1, wc2 = st.columns(2)
    with wc1:
        st.plotly_chart(chart_workflow_bars(), use_container_width=True, config={
                        "displayModeBar": False})
    with wc2:
        st.plotly_chart(chart_heatmap(), use_container_width=True,
                        config={"displayModeBar": False})


# ─── ANALYTICS ────────────────────────────────────────────────
def page_analytics():
    st.markdown("""
    <div class="page-header">
      <div><div class="page-title">Analytics</div>
      <div class="page-subtitle">Deep metrics · Performance intelligence · System insights</div></div>
    </div>""", unsafe_allow_html=True)
    S = st.session_state

    # Summary KPIs
    connected = sum(1 for a in S.api_configs if a.status == "connected")
    avg_ms = sum(a.response_ms for a in S.api_configs if a.status ==
                 "connected")/max(1, connected)
    total_tasks = sum(a.tasks_done for a in S.agents.values())
    pct = max(0, S.total_requests-S.total_errors)/max(1, S.total_requests)*100

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📊 Avg Latency",  f"{avg_ms:.0f}ms",     "connected APIs")
    c2.metric("✅ Success Rate", f"{pct:.2f}%",
              f"{S.total_errors} errors")
    c3.metric("⚡ Total Calls",  f"{S.total_requests:,}", "across all APIs")
    c4.metric("🧩 Tasks Exec",   f"{total_tasks:,}",     "all agents")

    tabs = st.tabs(
        ["📈 Traffic", "🤖 Agents", "⚙️ Workflows", "🔌 APIs", "🗺 Heatmap"])

    with tabs[0]:
        tc1, tc2 = st.columns(2)
        with tc1:
            st.plotly_chart(chart_requests(), use_container_width=True, config={
                            "displayModeBar": False})
        with tc2:
            st.plotly_chart(chart_error_trend(), use_container_width=True, config={
                            "displayModeBar": False})
        st.plotly_chart(chart_donut_success(), use_container_width=True, config={
                        "displayModeBar": False})

    with tabs[1]:
        st.plotly_chart(chart_agent_bars(), use_container_width=True, config={
                        "displayModeBar": False})
        df_a = pd.DataFrame([{"Agent": a.name, "Runs": a.runs_total, "Tasks": a.tasks_done,
                              "Errors": a.errors_total, "Status": a.status, "Avg Duration(s)": a.avg_duration_s}
                             for a in S.agents.values()])
        st.dataframe(df_a, use_container_width=True, height=240)

    with tabs[2]:
        st.plotly_chart(chart_workflow_bars(), use_container_width=True, config={
                        "displayModeBar": False})
        df_w = pd.DataFrame([{"Workflow": w.name, "Trigger": w.trigger, "Agent": w.agent,
                              "API": w.api_target, "Runs": w.runs_total, "Success%": w.success_rate,
                              "Avg(s)": w.avg_duration_s, "Active": w.active} for w in S.workflows])
        if not df_w.empty:
            st.dataframe(df_w, use_container_width=True, height=220)

    with tabs[3]:
        st.plotly_chart(chart_latency(), use_container_width=True,
                        config={"displayModeBar": False})
        st.plotly_chart(chart_provider_pie(), use_container_width=True, config={
                        "displayModeBar": False})
        df_api = pd.DataFrame([{"Name": a.name, "Method": a.method, "Status": a.status,
                                "Calls": a.calls_total, "Errors": a.errors_total, "Latency(ms)": a.response_ms,
                               "Error%": f"{a.errors_total/max(1,a.calls_total)*100:.1f}%"} for a in S.api_configs])
        st.dataframe(df_api, use_container_width=True, height=200)

    with tabs[4]:
        st.plotly_chart(chart_heatmap(), use_container_width=True,
                        config={"displayModeBar": False})
        st.markdown('<div class="info-box">Heatmap shows simulated 7-day hourly API traffic distribution across all registered endpoints.</div>', unsafe_allow_html=True)


# ─── SYSTEM LOGS ──────────────────────────────────────────────
def page_logs():
    st.markdown("""
    <div class="page-header">
      <div><div class="page-title">System Logs</div>
      <div class="page-subtitle">Real-time event stream · Full audit trail · Export ready</div></div>
    </div>""", unsafe_allow_html=True)
    S = st.session_state

    lc1, lc2, lc3, lc4 = st.columns([1, 1, 1, 2])
    log_filter = lc1.selectbox(
        "Level", ["ALL", "INFO", "OK", "WARN", "ERROR", "DEBUG", "SYS"], key="log_filter")
    log_source = lc2.text_input(
        "Source filter", placeholder="Agent:", key="log_src")
    log_limit = lc3.selectbox(
        "Lines", [20, 50, 100, 200], index=1, key="log_limit")
    _, clr = lc4.columns([3, 1])
    if clr.button("🗑 Clear", key="clear_logs"):
        S.logs = []
        st.rerun()

    logs = S.logs
    if log_filter != "ALL":
        logs = [e for e in logs if e.level == log_filter]
    if log_source:
        logs = [e for e in logs if log_source.lower() in e.source.lower()]

    sl1, sl2, sl3, sl4, sl5 = st.columns(5)

    def mini_kpi(col, cls, label, val):
        col.markdown(
            f'<div class="kpi-card {cls}" style="padding:12px 16px"><div class="kpi-label">{label}</div><div class="kpi-val" style="font-size:1.7rem">{val}</div></div>', unsafe_allow_html=True)
    mini_kpi(sl1, "kpi-blue", "Total", len(S.logs))
    mini_kpi(sl2, "kpi-green", "OK", sum(1 for e in S.logs if e.level == "OK"))
    mini_kpi(sl3, "kpi-red", "Errors",
             sum(1 for e in S.logs if e.level == "ERROR"))
    mini_kpi(sl4, "kpi-orange", "Warnings",
             sum(1 for e in S.logs if e.level == "WARN"))
    mini_kpi(sl5, "kpi-cyan", "System",
             sum(1 for e in S.logs if e.level == "SYS"))

    st.markdown('<div class="sec-lbl">LIVE EVENT STREAM</div>',
                unsafe_allow_html=True)
    render_logs(limit=int(log_limit))

    if S.logs:
        df = pd.DataFrame([{"ts": e.ts, "level": e.level, "source": e.source,
                            "message": e.message, "duration_ms": e.duration_ms} for e in S.logs])
        st.download_button("⬇ Export CSV", df.to_csv(index=False),
                           file_name=f"autoagent_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                           mime="text/csv", key="dl_logs")


# ─── SETTINGS ─────────────────────────────────────────────────
def page_settings():
    st.markdown("""
    <div class="page-header">
      <div><div class="page-title">Settings</div>
      <div class="page-subtitle">Configure · Tune · Manage — Platform Configuration</div></div>
    </div>""", unsafe_allow_html=True)
    S = st.session_state
    cfg = S.settings

    tc1, tc2 = st.columns(2, gap="large")

    with tc1:
        st.markdown(
            '<div class="settings-section"><div class="settings-title">⚡ Runtime Config</div>', unsafe_allow_html=True)
        cfg.auto_retry = st.toggle(
            "Auto-retry on failure", value=cfg.auto_retry, key="set_retry")
        cfg.max_retries = st.slider(
            "Max Retries", 1, 10, cfg.max_retries, key="set_max_ret")
        cfg.log_level = st.selectbox("Log Level", ["DEBUG", "INFO", "WARN", "ERROR"],
                                     index=["DEBUG", "INFO", "WARN", "ERROR"].index(cfg.log_level), key="set_loglvl")
        cfg.rate_limit_global = st.number_input("Global Rate Limit (req/min)", 100, 100000,
                                                cfg.rate_limit_global, step=100, key="set_rl")
        cfg.cache_ttl_s = st.slider(
            "Cache TTL (seconds)", 30, 3600, cfg.cache_ttl_s, step=30, key="set_cache")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown(
            '<div class="settings-section"><div class="settings-title">🌍 Localisation</div>', unsafe_allow_html=True)
        cfg.timezone = st.selectbox("Timezone", ["UTC", "US/Eastern", "US/Pacific", "Europe/London",
                                                 "Europe/Berlin", "Asia/Tokyo", "Asia/Singapore"],
                                    index=["UTC", "US/Eastern", "US/Pacific", "Europe/London", "Europe/Berlin", "Asia/Tokyo", "Asia/Singapore"].index(
                                        cfg.timezone) if cfg.timezone in ["UTC", "US/Eastern", "US/Pacific", "Europe/London", "Europe/Berlin", "Asia/Tokyo", "Asia/Singapore"] else 0,
                                    key="set_tz")
        st.markdown('</div>', unsafe_allow_html=True)

    with tc2:
        st.markdown(
            '<div class="settings-section"><div class="settings-title">🔔 Alerts & Notifications</div>', unsafe_allow_html=True)
        cfg.alert_email = st.text_input("Alert Email", value=cfg.alert_email,
                                        placeholder="ops@company.com", key="set_email")
        cfg.webhook_secret = st.text_input("Webhook Secret", value=cfg.webhook_secret,
                                           type="password", placeholder="whsec_****", key="set_ws")
        err_thresh = st.slider(
            "Error Rate Alert Threshold (%)", 1, 50, 10, key="set_errthr")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown(
            '<div class="settings-section"><div class="settings-title">🗄️ Data Management</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="info-box">Log entries: {len(S.logs)}/300 &nbsp;·&nbsp; APIs registered: {len(S.api_configs)} &nbsp;·&nbsp; Workflows: {len(S.workflows)}</div>', unsafe_allow_html=True)
        dc1, dc2 = st.columns(2)
        with dc1:
            if st.button("🗑 Clear All Logs", key="set_clrlogs", use_container_width=True):
                S.logs = []
                add_log("Settings", "Logs cleared by user", "WARN")
                st.success("Logs cleared.")
        with dc2:
            if st.button("↺ Reset Counters", key="set_rstcnt", use_container_width=True):
                S.total_requests = S.total_errors = S.total_workflows = S.total_agents_run = 0
                S.requests_history = S.error_history = S.agent_history = S.wf_history = []
                add_log("Settings", "Counters reset", "WARN")
                st.success("Counters reset.")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="sec-lbl">PLATFORM INFO</div>',
                unsafe_allow_html=True)
    pi1, pi2, pi3, pi4 = st.columns(4)
    pi1.metric("🔖 Version", "v3.0", "production")
    pi2.metric("🐍 Runtime", "Python 3.11", "streamlit 1.x")
    pi3.metric("📦 APIs", "5 registered",
               f"{sum(1 for a in S.api_configs if a.status=='connected')} healthy")
    pi4.metric("🕐 Uptime", S.uptime_start[:10], "since deploy")

    st.markdown('<div class="ok-box">✓ All configuration saved in-session. Export your config via the API to persist across restarts.</div>', unsafe_allow_html=True)
    S.settings = cfg


# ═══════════════════════════════════════════════════════════════
# AUTO-TICK ENGINE
# ═══════════════════════════════════════════════════════════════
def run_auto_tick():
    S = st.session_state
    tick = S.auto_tick
    tick_agents()
    tick_pipeline()
    simulate_api_calls()
    if tick % 3 == 0:
        auto_run_workflows()
    if tick % 8 == 0:
        idle = [k for k, a in S.agents.items() if a.status == "idle"]
        if idle and random.random() < 0.55:
            start_agent(random.choice(idle))
    if tick % 15 == 0 and random.random() < 0.3:
        msgs = ["Anomaly detected — auto-correcting", "Cache invalidated — refreshing", "Retry queue flushed",
                "Load balancer health check passed", "Checkpoint saved to store"]
        add_log("System", random.choice(msgs), "INFO")
    _push_history("requests_history",  random.randint(4, 32))
    _push_history("error_history",     random.randint(0, 4))
    _push_history("agent_history",     sum(
        1 for a in S.agents.values() if a.status == "running"))
    _push_history("latency_history",   random.randint(80, 600))
    _push_history("throughput_history", random.randint(50, 500))
    S.auto_tick += 1

# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════


def main():
    S = st.session_state

    # ── SIDEBAR
    with st.sidebar:
        st.markdown("""
        <div class="brand-wrap">
          <div class="brand-hex">⬡</div>
          <div class="brand-name">AUTOAGENT</div>
          <div class="brand-ver">v3.0 · MISSION CONTROL</div>
        </div>""", unsafe_allow_html=True)
        st.markdown("---")

        st.markdown('<div class="sb-section">NAVIGATION</div>',
                    unsafe_allow_html=True)
        nav_options = [
            "🏠  Dashboard", "🔌  API Gateway", "🤖  AI Agents",
            "⚙️  Workflows", "📊  Analytics", "📋  System Logs", "⚙️  Settings",
        ]
        page = st.radio("", nav_options,
                        index=nav_options.index(
                            S.nav_page) if S.nav_page in nav_options else 0,
                        key="nav_radio", label_visibility="collapsed")
        S.nav_page = page

        st.markdown("---")
        st.markdown('<div class="sb-section">AUTO RUNNER</div>',
                    unsafe_allow_html=True)

        ac1, ac2 = st.columns(2)
        with ac1:
            if st.button("▶ START" if not S.auto_running else "● LIVE", key="auto_start"):
                S.auto_running = True
                add_log("AutoRunner", "Simulation engine started", "SYS")
        with ac2:
            if st.button("⏹ STOP", key="auto_stop"):
                S.auto_running = False
                add_log("AutoRunner", "Auto-runner paused", "WARN")

        S.auto_speed = st.selectbox(
            "Speed", [1, 2, 3, 5, 10], index=1, key="speed_sb", label_visibility="collapsed")

        dot_c = "#00e5a0" if S.auto_running else "#ff4d6a"
        dot_l = "LIVE · AUTO RUNNING" if S.auto_running else "PAUSED · IDLE"
        st.markdown(f"""
        <div style="background:rgba(5,7,16,0.95);border:1px solid rgba(255,255,255,0.04);
          border-radius:8px;padding:9px 14px;text-align:center;margin:4px 0">
          <span style="display:inline-block;width:6px;height:6px;border-radius:50%;background:{dot_c};
            box-shadow:0 0 8px {dot_c};margin-right:7px;vertical-align:middle;
            {'animation:pulse 1.5s infinite' if S.auto_running else ''}"></span>
          <span style="font-family:JetBrains Mono,monospace;font-size:0.58rem;color:{dot_c};letter-spacing:1px">{dot_l}</span>
        </div>""", unsafe_allow_html=True)

        st.markdown("---")
        st.markdown('<div class="sb-section">QUICK STATS</div>',
                    unsafe_allow_html=True)
        running_n = sum(1 for a in S.agents.values() if a.status == "running")
        active_wf = sum(1 for w in S.workflows if w.active)
        connected = sum(1 for a in S.api_configs if a.status == "connected")
        pct = max(0, S.total_requests-S.total_errors) / \
            max(1, S.total_requests)*100
        st.markdown(f"""
        <div style="font-family:JetBrains Mono,monospace;font-size:0.6rem;color:#1e2840;line-height:2.3">
          <div style="display:flex;justify-content:space-between"><span>⬡ APIs</span><span style="color:#3a4565">{connected}/{len(S.api_configs)} live</span></div>
          <div style="display:flex;justify-content:space-between"><span>🤖 Agents</span><span style="color:#3a4565">{running_n}/{len(S.agents)} running</span></div>
          <div style="display:flex;justify-content:space-between"><span>⚙️ Workflows</span><span style="color:#3a4565">{active_wf}/{len(S.workflows)} active</span></div>
          <div style="display:flex;justify-content:space-between"><span>⚡ Requests</span><span style="color:#3a4565">{S.total_requests:,}</span></div>
          <div style="display:flex;justify-content:space-between"><span>✅ Success</span><span style="color:{'#00e5a0' if pct>=95 else '#ff9f43' if pct>=85 else '#ff4d6a'}">{pct:.1f}%</span></div>
          <div style="display:flex;justify-content:space-between"><span>📋 Logs</span><span style="color:#3a4565">{len(S.logs)}</span></div>
          <div style="display:flex;justify-content:space-between"><span>🔄 Ticks</span><span style="color:#3a4565">#{S.auto_tick:,}</span></div>
        </div>""", unsafe_allow_html=True)

        st.markdown("---")
        if st.button("🗑 Reset All Data", key="reset_all"):
            for k in ["total_requests", "total_errors", "total_workflows", "total_agents_run"]:
                S[k] = 0
            for k in ["requests_history", "error_history", "agent_history", "wf_history", "latency_history", "throughput_history", "logs"]:
                S[k] = []
            for aid in S.agents:
                stop_agent(aid)
            add_log("System", "Full data reset by user", "WARN")
            st.rerun()

    # ── AUTO TICK
    if S.auto_running:
        for _ in range(max(1, S.auto_speed)):
            run_auto_tick()

    # ── ROUTER
    nav = S.nav_page
    if "Dashboard" in nav:
        page_dashboard()
    elif "API Gateway" in nav:
        page_api_gateway()
    elif "AI Agents" in nav:
        page_agents()
    elif "Workflows" in nav:
        page_workflows()
    elif "Analytics" in nav:
        page_analytics()
    elif "Logs" in nav:
        page_logs()
    elif "Settings" in nav:
        page_settings()

    st.markdown(f"""
    <div class="app-footer">
      ⬡ AutoAgent v3.0 · Mission Control · Built with Streamlit + Plotly ·
      Tick #{S.auto_tick:,} · {_ts_short()} UTC · {sum(1 for a in S.api_configs if a.status=='connected')} APIs healthy
    </div>""", unsafe_allow_html=True)

    if S.auto_running:
        import time as t
        t.sleep(max(0.35, 1.8/S.auto_speed))
        st.rerun()


init_session()
main()
