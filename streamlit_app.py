"""NutriOS Streamlit MVP frontend backed by the real FastAPI nutrition crew."""

from __future__ import annotations

import streamlit as st

from components.api_client import AGENT_ANALYSIS_PATH, API_BASE_URL, post_agent_analysis, stream_agent_analysis
from components.ai_crew_workspace import render_ai_crew_workspace
from components.profile_form import render_profile_form
from components.results_view import render_results

SESSION_RESULT = "nutrios_mvp_analysis_result"
SESSION_ERROR = "nutrios_mvp_analysis_error"
SESSION_STAGE = "nutrios_mvp_stage"
SESSION_PROFILE = "nutrios_mvp_profile_payload"
SESSION_SELECTED_AGENT = "nutrios_mvp_selected_agent"

STAGE_WELCOME = "welcome"
STAGE_PROFILE = "profile"
STAGE_BRIEF = "brief"
STAGE_WORKSPACE = "workspace"
STAGE_RESULTS = "results"

STAGE_ORDER = [STAGE_WELCOME, STAGE_PROFILE, STAGE_BRIEF, STAGE_WORKSPACE, STAGE_RESULTS]
STAGE_LABELS = {
    STAGE_WELCOME: "Welcome",
    STAGE_PROFILE: "Profile",
    STAGE_BRIEF: "Brief",
    STAGE_WORKSPACE: "AI Crew",
    STAGE_RESULTS: "Final Plan",
}


def _render_global_css() -> None:
    st.markdown(
        """
        <style>
          :root {
            --nutrios-primary: #444d88;
            --nutrios-primary-deep: #2c366f;
            --nutrios-accent: #6fe6c9;
            --nutrios-highlight: #a78bfa;
            --nutrios-bg: #f3f5fa;
            --nutrios-text: #1c1f2e;
            --nutrios-muted: #5c6178;
            --nutrios-subtle: #8b90a8;
            --nutrios-border: rgba(68, 77, 136, 0.12);
            --nutrios-shadow: 0 18px 48px rgba(68, 77, 136, 0.10);
            --nutrios-shadow-soft: 0 10px 30px rgba(68, 77, 136, 0.075);
          }
          .stApp {
            background-color: var(--nutrios-bg);
            background-image:
              radial-gradient(ellipse 120% 80% at 50% -20%, rgba(167, 139, 250, 0.14) 0%, transparent 56%),
              radial-gradient(at 0% 0%, rgba(111, 230, 201, 0.18) 0, transparent 42%),
              radial-gradient(at 100% 6%, rgba(68, 77, 136, 0.10) 0, transparent 40%),
              radial-gradient(at 80% 100%, rgba(185, 193, 255, 0.18) 0, transparent 44%);
          }
          [data-testid="stHeader"] { background: transparent; }
          .block-container { max-width: 1560px; padding-top: 0rem; padding-bottom: 3rem; }
          #MainMenu, footer, [data-testid="stDecoration"], [data-testid="stToolbar"] { visibility: hidden; height: 0; }
          h1, h2, h3, h4 { color: var(--nutrios-text); letter-spacing: -0.03em; }
          p, li, label, .stMarkdown { color: var(--nutrios-muted); }
          section.main > div { gap: 1.25rem; }
          div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {
            border-color: var(--nutrios-border) !important;
            border-radius: 26px !important;
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.88) 0%, rgba(255,255,255,0.70) 100%) !important;
            box-shadow: var(--nutrios-shadow-soft) !important;
            backdrop-filter: blur(14px) saturate(1.08);
          }
          .stButton > button, .stFormSubmitButton > button {
            border-radius: 999px !important;
            border: 1px solid rgba(68, 77, 136, 0.28) !important;
            background: linear-gradient(135deg, var(--nutrios-primary) 0%, #343c70 100%) !important;
            color: #f8f9ff !important;
            font-weight: 700 !important;
            padding: 0.72rem 1.2rem !important;
            box-shadow: 0 8px 20px rgba(68, 77, 136, 0.16) !important;
          }
          .stButton > button p, .stFormSubmitButton > button p {
            color: #f8f9ff !important;
            font-weight: 700 !important;
            margin: 0 !important;
          }
          .stButton > button:hover, .stFormSubmitButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 14px 32px rgba(68, 77, 136, 0.18), 0 0 24px rgba(111, 230, 201, 0.18) !important;
          }
          button[kind="secondary"] {
            background: rgba(255, 255, 255, 0.86) !important;
            color: var(--nutrios-primary) !important;
            border: 1px solid rgba(68, 77, 136, 0.18) !important;
            box-shadow: none !important;
          }
          button[kind="secondary"] p {
            color: var(--nutrios-primary) !important;
          }
          details[data-testid="stExpander"] {
            border: 1px solid rgba(68, 77, 136, 0.12) !important;
            border-radius: 24px !important;
            background: rgba(255,255,255,0.88) !important;
            box-shadow: var(--nutrios-shadow-soft) !important;
            margin: 1.05rem 0 !important;
            overflow: hidden;
          }
          details[data-testid="stExpander"] summary {
            padding: 1rem 1.15rem !important;
            font-weight: 800 !important;
            color: var(--nutrios-primary-deep) !important;
          }
          div[data-testid="stProgress"] > div > div {
            background-color: var(--nutrios-accent) !important;
          }
          section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(255, 255, 255, 0.94) 0%, rgba(246, 247, 251, 0.98) 100%);
            border-right: 1px solid var(--nutrios-border);
          }
          section[data-testid="stSidebar"] [data-testid="stSidebarNav"] { display: none; }
          section[data-testid="stSidebar"] .stCodeBlock { display: none; }
          .nutrios-hero,
          .st-key-nutrios_welcome_hero {
            min-height: min(760px, calc(100vh - 1.5rem));
            width: min(1560px, calc(100vw - 2.5rem));
            margin-left: calc(50% - min(780px, calc(50vw - 1.25rem)));
            border: 1px solid rgba(255,255,255,0.62);
            border-radius: 38px;
            padding: clamp(1rem, 2.1vw, 2.35rem);
            background:
              radial-gradient(circle at 7% 14%, rgba(111, 230, 201, 0.21), transparent 32%),
              radial-gradient(circle at 86% 8%, rgba(68, 77, 136, 0.12), transparent 34%),
              radial-gradient(circle at 78% 92%, rgba(185, 193, 255, 0.24), transparent 38%),
              linear-gradient(135deg, rgba(255,255,255,0.72) 0%, rgba(246,248,253,0.76) 100%);
            margin-bottom: 0;
            box-shadow: var(--nutrios-shadow);
            position: relative;
            overflow: hidden;
            animation: nutrios-hero-in 700ms ease-out both, nutrios-bg-drift 14s ease-in-out infinite alternate;
          }
          .nutrios-hero::after,
          .st-key-nutrios_welcome_hero::after {
            content: "";
            position: absolute;
            right: -90px;
            top: -90px;
            width: 260px;
            height: 260px;
            border-radius: 50%;
            background: rgba(111, 230, 201, 0.16);
            filter: blur(10px);
          }
          .nutrios-hero::before,
          .st-key-nutrios_welcome_hero::before {
            content: "";
            position: absolute;
            right: 5%;
            bottom: 8%;
            width: 180px;
            height: 180px;
            border-radius: 999px;
            background: radial-gradient(circle, rgba(111,230,201,0.42) 0%, rgba(167,139,250,0.22) 46%, transparent 70%);
            box-shadow: 0 0 80px rgba(111,230,201,0.32);
            opacity: 0.78;
          }
          .nutrios-title {
            margin: 0;
            color: var(--nutrios-primary-deep);
            font-size: clamp(3.55rem, 6.25vw, 6.00rem);
            letter-spacing: -0.04em;
            line-height: 0.98;
            position: relative;
            z-index: 1;
          }
          .nutrios-title-accent {
            background: linear-gradient(100deg, var(--nutrios-primary-deep) 0%, #247b71 48%, var(--nutrios-accent) 100%);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
          }
          .nutrios-subtitle {
            display: inline-flex;
            margin: 0 0 1rem;
            color: #006b59;
            background: rgba(111, 230, 201, 0.18);
            border: 1px solid rgba(111, 230, 201, 0.35);
            border-radius: 999px;
            padding: 0.42rem 0.82rem;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            position: relative;
            z-index: 1;
          }
          .nutrios-copy {
            color: var(--nutrios-muted);
            line-height: 1.75;
            margin: 1.2rem 0 0;
            max-width: 34rem;
            font-size: clamp(1rem, 1.18vw, 1.22rem);
            position: relative;
            z-index: 1;
          }
          .nutrios-welcome-nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            margin-bottom: clamp(1.2rem, 3.2vh, 2.6rem);
            padding: 1rem 3rem;
            border: 1px solid rgba(255,255,255,0.48);
            border-radius: 999px;
            background: rgba(255,255,255,0.34);
            backdrop-filter: blur(18px) saturate(1.08);
            box-shadow: 0 12px 32px rgba(68,77,136,0.055);
            position: relative;
            z-index: 2;
          }
          .nutrios-welcome-nav .nutrios-welcome-logo {
            margin: 0;
            color: var(--nutrios-primary-deep);
            font-size: clamp(1.65rem, 2.05vw, 2.15rem) !important;
            font-weight: 850;
            letter-spacing: -0.055em;
          }
          .nutrios-welcome-links {
            display: flex;
            align-items: center;
            gap: clamp(1rem, 4vw, 3rem);
            color: var(--nutrios-text);
            font-weight: 800;
          }
          .nutrios-welcome-layout {
            display: grid;
            grid-template-columns: minmax(0, 0.48fr) minmax(0, 0.52fr);
            align-items: center;
            gap: clamp(2rem, 4.5vw, 5.5rem);
            position: relative;
            z-index: 1;
          }
          .nutrios-hero-actions {
            display: flex;
            flex-wrap: wrap;
            gap: 1rem;
            margin-top: 1.25rem;
          }
          .nutrios-hero-actions-primary {
            max-width: 280px;
          }
          .nutrios-hero-actions-primary .stButton > button {
            min-height: 3.9rem;
            border-radius: 14px !important;
            font-size: 1.05rem !important;
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
            opacity: 1 !important;
            font-family: inherit !important;
            font-weight: 800 !important;
            text-shadow: 0 1px 1px rgba(0,0,0,0.28);
            background: linear-gradient(135deg, #2c366f 0%, #1f285b 100%) !important;
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.16), 0 22px 44px rgba(68,77,136,0.24) !important;
          }
          .nutrios-hero-actions-primary .stButton > button *,
          .nutrios-hero-actions-primary .stButton > button p,
          .nutrios-hero-actions-primary .stButton > button span {
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
            opacity: 1 !important;
            font-family: inherit !important;
            font-weight: 800 !important;
          }
          .st-key-nutrios_welcome_hero div[data-testid="stButton"]:first-of-type button,
          .st-key-nutrios_welcome_hero div[data-testid="stButton"]:first-of-type button *,
          .st-key-nutrios_welcome_hero div[data-testid="stButton"]:first-of-type button p,
          .st-key-nutrios_welcome_hero div[data-testid="stButton"]:first-of-type button span {
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
            opacity: 1 !important;
            font-family: inherit !important;
            font-weight: 800 !important;
          }
          .st-key-nutrios_start_journey button {
            background: linear-gradient(135deg, #2c366f 0%, #1f285b 100%) !important;
            border: 1px solid rgba(68,77,136,0.28) !important;
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
          }
          .st-key-nutrios_start_journey button *,
          .st-key-nutrios_start_journey button p,
          .st-key-nutrios_start_journey button span {
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
            opacity: 1 !important;
            font-family: inherit !important;
            font-weight: 800 !important;
          }
          .nutrios-secondary-cta {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            min-height: 3.5rem;
            border-radius: 14px;
            padding: 0 1.8rem;
            background: rgba(255,255,255,0.68);
            border: 1px solid rgba(68,77,136,0.24);
            color: var(--nutrios-primary-deep);
            font-weight: 900;
            box-shadow: 0 14px 34px rgba(44,54,111,0.08);
            backdrop-filter: blur(14px) saturate(1.08);
          }
          .nutrios-crew-visual {
            min-height: clamp(435px, 51vh, 575px);
            position: relative;
            display: flex;
            align-items: center;
            justify-content: center;
          }
          .nutrios-crew-visual::before {
            content: "";
            position: absolute;
            width: clamp(260px, 30vw, 430px);
            aspect-ratio: 1;
            border-radius: 999px;
            background: radial-gradient(circle, rgba(111,230,201,0.18) 0%, rgba(68,77,136,0.10) 42%, transparent 72%);
            filter: blur(18px);
            transform: translate(-2%, 3%);
          }
          .nutrios-ai-core {
            width: clamp(208px, 21.6vw, 315px);
            aspect-ratio: 1;
            border-radius: 999px;
            padding: 4px;
            background: linear-gradient(145deg, var(--nutrios-primary-deep), var(--nutrios-accent));
            box-shadow: 0 32px 95px rgba(68,77,136,0.20), 0 0 70px rgba(111,230,201,0.18);
            animation: nutrios-core-pulse 4.8s ease-in-out infinite;
            transform: translate(-2%, 3%);
          }
          .nutrios-ai-core-inner {
            width: 100%;
            height: 100%;
            border-radius: inherit;
            background:
              radial-gradient(circle at 35% 30%, rgba(111,230,201,0.10), transparent 38%),
              #ffffff;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--nutrios-primary-deep);
            font-size: clamp(3.4rem, 7vw, 5rem);
          }
          .nutrios-floating-agent {
            position: absolute;
            width: min(13.6rem, 42vw);
            border: 1px solid rgba(255,255,255,0.68);
            border-radius: 20px;
            padding: 1.12rem;
            background: rgba(255,255,255,0.80);
            backdrop-filter: blur(26px) saturate(1.14);
            box-shadow: 0 16px 42px rgba(44,54,111,0.10);
            animation: nutrios-card-float 5.8s ease-in-out infinite;
            transition: transform 260ms ease, box-shadow 260ms ease, border-color 260ms ease;
          }
          .nutrios-floating-agent:hover {
            transform: translateY(-7px) scale(1.015);
            box-shadow: 0 30px 64px rgba(44,54,111,0.18);
            border-color: rgba(111,230,201,0.38);
          }
          .nutrios-floating-agent strong {
            display: block;
            color: var(--nutrios-text);
            font-weight: 850;
            font-size: 0.78rem;
            margin-bottom: 0.5rem;
          }
          .nutrios-floating-agent span {
            color: #4d536b;
            font-size: 0.78rem;
            line-height: 1.45;
          }
          .nutrios-floating-icon {
            width: 2rem;
            height: 2rem;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            border-radius: 999px;
            margin-bottom: 0.55rem;
            background: rgba(111,230,201,0.20);
            color: #006b59;
          }
          .nutrios-agent-nutrition { top: 9%; right: 7%; animation-delay: -0.8s; }
          .nutrios-agent-meal { top: 36%; left: 3%; animation-delay: -2.1s; }
          .nutrios-agent-habit { right: 5%; bottom: 19%; animation-delay: -3.4s; }
          .nutrios-agent-health { left: 24%; bottom: 4%; animation-delay: -5s; }
          @keyframes nutrios-hero-in {
            from { opacity: 0; transform: translateY(18px); }
            to { opacity: 1; transform: translateY(0); }
          }
          @keyframes nutrios-bg-drift {
            from { background-position: 0% 0%, 100% 0%, 80% 100%, 0% 0%; }
            to { background-position: 7% 4%, 93% 5%, 73% 94%, 0% 0%; }
          }
          @keyframes nutrios-core-pulse {
            0%, 100% { scale: 1; filter: drop-shadow(0 0 0 rgba(111,230,201,0)); }
            50% { scale: 1.045; filter: drop-shadow(0 0 46px rgba(111,230,201,0.34)); }
          }
          @keyframes nutrios-card-float {
            0%, 100% { translate: 0 0; }
            50% { translate: 0 -22px; }
          }
          .nutrios-agent-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.9rem;
            margin-top: 1.6rem;
            position: relative;
            z-index: 1;
          }
          .nutrios-agent-card {
            border: 1px solid rgba(255,255,255,0.68);
            border-radius: 22px;
            padding: 1.1rem;
            background: rgba(255,255,255,0.76);
            box-shadow: 0 18px 40px rgba(44,54,111,0.09);
            transition: transform 160ms ease, box-shadow 160ms ease, border-color 160ms ease;
          }
          .nutrios-agent-card:hover {
            transform: translateY(-3px);
            border-color: rgba(111, 230, 201, 0.34);
            box-shadow: 0 24px 52px rgba(44,54,111,0.13);
          }
          .nutrios-agent-card strong { color: var(--nutrios-primary-deep); display: block; margin-bottom: 0.25rem; }
          .nutrios-agent-card span { color: var(--nutrios-muted); font-size: 0.9rem; line-height: 1.5; }
          .nutrios-workspace-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 1.15rem;
            margin: 1.2rem 0 1.4rem;
          }
          .nutrios-workspace-panel {
            min-height: 275px;
            border: 1px solid rgba(255,255,255,0.72);
            border-radius: 28px;
            padding: 1.25rem;
            background:
              linear-gradient(145deg, rgba(255,255,255,0.88), rgba(246,248,252,0.76)),
              radial-gradient(circle at 100% 0%, rgba(111,230,201,0.16), transparent 34%);
            box-shadow: var(--nutrios-shadow-soft);
            backdrop-filter: blur(16px) saturate(1.08);
          }
          .nutrios-workspace-panel-head {
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            gap: 0.85rem;
            margin-bottom: 0.85rem;
          }
          .nutrios-agent-icon {
            width: 2.45rem;
            height: 2.45rem;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            border-radius: 18px;
            background: linear-gradient(135deg, rgba(111,230,201,0.24), rgba(167,139,250,0.16));
            color: var(--nutrios-primary-deep);
            font-size: 1.15rem;
            box-shadow: inset 0 0 0 1px rgba(255,255,255,0.65);
          }
          .nutrios-workspace-title {
            margin: 0;
            color: var(--nutrios-primary-deep);
            font-weight: 850;
            letter-spacing: -0.035em;
          }
          .nutrios-workspace-role {
            margin: 0.25rem 0 0;
            color: var(--nutrios-muted);
            font-size: 0.9rem;
            line-height: 1.55;
          }
          .nutrios-live-preview {
            min-height: 104px;
            max-height: 145px;
            overflow: hidden;
            margin-top: 1rem;
            padding: 0.95rem;
            border-radius: 18px;
            border: 1px solid rgba(68,77,136,0.09);
            background: rgba(255,255,255,0.64);
            color: var(--nutrios-muted);
            white-space: pre-wrap;
            font-size: 0.82rem;
            line-height: 1.5;
          }
          .nutrios-detail-panel {
            border: 1px solid rgba(68,77,136,0.11);
            border-radius: 28px;
            padding: 1.25rem;
            margin: 1.25rem 0;
            background: linear-gradient(135deg, rgba(255,255,255,0.90), rgba(246,248,252,0.82));
            box-shadow: var(--nutrios-shadow-soft);
          }
          .nutrios-detail-body {
            max-height: 420px;
            overflow: auto;
            white-space: pre-wrap;
            border-radius: 18px;
            background: rgba(255,255,255,0.70);
            border: 1px solid rgba(68,77,136,0.09);
            padding: 1rem;
            color: var(--nutrios-muted);
            font-size: 0.88rem;
            line-height: 1.6;
          }
          .nutrios-section-gap { height: 1.35rem; }
          .nutrios-stat-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 1.05rem;
            margin: 1rem 0 1.75rem;
          }
          .nutrios-stat-card {
            border: 1px solid rgba(68, 77, 136, 0.11);
            border-radius: 24px;
            background:
              linear-gradient(180deg, rgba(255,255,255,0.96) 0%, rgba(251,252,255,0.90) 100%),
              radial-gradient(circle at 100% 0%, rgba(111,230,201,0.18), transparent 34%);
            padding: 1.35rem;
            box-shadow: var(--nutrios-shadow-soft);
            position: relative;
            overflow: hidden;
          }
          .nutrios-stat-card::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 4px;
            background: linear-gradient(90deg, var(--nutrios-accent), rgba(167,139,250,0.65));
          }
          .nutrios-stat-label {
            margin: 0;
            color: var(--nutrios-subtle);
            font-size: 0.82rem;
            font-weight: 800;
            letter-spacing: 0.06em;
            text-transform: uppercase;
          }
          .nutrios-stat-value {
            margin: 0.35rem 0 0;
            color: var(--nutrios-primary-deep);
            font-size: 2rem;
            font-weight: 800;
            letter-spacing: -0.04em;
          }
          .nutrios-stat-helper {
            display: inline-block;
            margin-top: 0.55rem;
            border-radius: 999px;
            background: rgba(111, 230, 201, 0.20);
            color: #14523f;
            padding: 0.22rem 0.55rem;
            font-size: 0.78rem;
            font-weight: 700;
          }
          .nutrios-muted-card {
            border: 1px solid rgba(68, 77, 136, 0.10);
            border-radius: 20px;
            background: linear-gradient(135deg, rgba(255,255,255,0.78) 0%, rgba(246,247,251,0.92) 100%);
            padding: 1.1rem;
            margin: 1rem 0;
          }
          .nutrios-day-card {
            border: 1px solid rgba(68, 77, 136, 0.10);
            border-radius: 20px;
            background: #ffffff;
            padding: 1.05rem;
            margin: 0.85rem 0;
            box-shadow: 0 8px 18px rgba(68, 77, 136, 0.055);
          }
          .nutrios-day-title {
            margin: 0 0 0.5rem;
            color: var(--nutrios-primary-deep);
            font-weight: 800;
          }
          .nutrios-form-intro {
            max-width: 46rem;
            margin: 0 0 1.25rem;
            line-height: 1.65;
          }
          .nutrios-agent-subhead {
            color: var(--nutrios-primary-deep);
            font-weight: 800;
            margin: 0.35rem 0 0.75rem;
          }
          .nutrios-sidebar-logo {
            margin: 0;
            color: var(--nutrios-primary-deep);
            font-size: 1.25rem;
            font-weight: 800;
            letter-spacing: -0.04em;
          }
          .nutrios-status-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            margin: 0.75rem 0 0.25rem;
            padding: 0.38rem 0.7rem;
            border-radius: 999px;
            background: rgba(111,230,201,0.20);
            color: #14523f;
            border: 1px solid rgba(111,230,201,0.34);
            font-size: 0.78rem;
            font-weight: 800;
          }
          .nutrios-status-dot {
            width: 0.45rem;
            height: 0.45rem;
            border-radius: 999px;
            background: var(--nutrios-accent);
            box-shadow: 0 0 0 4px rgba(111,230,201,0.18);
          }
          .nutrios-stepper {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.35rem;
            margin: 0 auto 1.25rem;
            overflow-x: auto;
            padding: 0.2rem 0.1rem 0.35rem;
          }
          .nutrios-step {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            min-width: 0;
            border-radius: 999px;
            padding: 0.55rem 0.7rem;
            color: var(--nutrios-subtle);
            font-size: 0.82rem;
            font-weight: 800;
            white-space: nowrap;
            text-decoration: none;
          }
          a.nutrios-step:hover {
            transform: translateY(-1px);
            box-shadow: 0 10px 22px rgba(68,77,136,0.10);
          }
          .nutrios-step-divider {
            width: 1.6rem;
            height: 1px;
            background: rgba(68,77,136,0.16);
            flex: 0 0 auto;
          }
          .nutrios-step-index {
            width: 1.55rem;
            height: 1.55rem;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex: 0 0 auto;
            border-radius: 999px;
            background: rgba(68,77,136,0.08);
            color: var(--nutrios-primary);
            font-size: 0.76rem;
          }
          .nutrios-step-complete {
            color: #14523f;
            background: rgba(111,230,201,0.12);
          }
          .nutrios-step-complete .nutrios-step-index {
            background: rgba(111,230,201,0.26);
            color: #14523f;
          }
          .nutrios-step-active {
            color: #ffffff;
            background: linear-gradient(135deg, var(--nutrios-primary), #343c70);
            box-shadow: 0 12px 28px rgba(68,77,136,0.18);
          }
          .nutrios-step-active .nutrios-step-index {
            background: rgba(255,255,255,0.20);
            color: #ffffff;
          }
          .nutrios-step-disabled {
            opacity: 0.48;
            cursor: not-allowed;
          }
          @media (max-width: 760px) {
            .nutrios-agent-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
            .nutrios-workspace-grid { grid-template-columns: 1fr; }
            .nutrios-stat-grid { grid-template-columns: 1fr; }
            .nutrios-stepper { justify-content: flex-start; }
            .nutrios-hero, .st-key-nutrios_welcome_hero { width: 100%; margin-left: 0; min-height: auto; border-radius: 28px; }
            .nutrios-welcome-layout { grid-template-columns: 1fr; }
            .nutrios-welcome-links { display: none; }
            .nutrios-crew-visual { min-height: auto; display: grid; grid-template-columns: 1fr; gap: 0.8rem; }
            .nutrios-ai-core { width: min(260px, 78vw); margin: 1rem auto; }
            .nutrios-floating-agent { position: static; width: auto; }
            .nutrios-agent-health { left: auto; bottom: auto; }
            .nutrios-hero-actions-primary { width: 100%; }
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _setup_page() -> None:
    st.set_page_config(page_title="NutriOS", page_icon="🌿", layout="centered")
    _render_global_css()


def _render_welcome() -> None:
    with st.container(key="nutrios_welcome_hero"):
        st.markdown(
            """
            <header class="nutrios-welcome-nav">
              <p class="nutrios-welcome-logo">NutriOS</p>
              <div class="nutrios-welcome-links">
                <span>Home</span>
                <span>Agent Crew</span>
              </div>
            </header>
            """,
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns([0.45, 0.55])
        with c1:
            st.markdown(
                """
                <p class="nutrios-subtitle">✦ AI NUTRITION CREW</p>
                <h1 class="nutrios-title">Your Personal AI <span class="nutrios-title-accent">Nutrition</span><br />Crew</h1>
                <p class="nutrios-copy">
                  NutriOS analyzes your profile and lets four specialized AI agents build a personalized nutrition plan for your goals, habits, and lifestyle.
                </p>
                """,
                unsafe_allow_html=True,
            )
            st.markdown('<div style="height:84px"></div>', unsafe_allow_html=True)
            cta_primary, cta_secondary = st.columns([0.48, 0.52])
            with cta_primary:
                if st.button("Start Your Journey", key="nutrios_start_journey", use_container_width=True):
                    st.session_state[SESSION_STAGE] = STAGE_PROFILE
                    st.rerun()
            with cta_secondary:
                st.markdown('<span class="nutrios-secondary-cta">Meet the AI Crew</span>', unsafe_allow_html=True)
        with c2:
            st.markdown(
                """
                <div class="nutrios-crew-visual" id="agent-crew">
                  <div class="nutrios-ai-core">
                    <div class="nutrios-ai-core-inner">⌘</div>
                  </div>
                  <div class="nutrios-floating-agent nutrios-agent-nutrition">
                    <div class="nutrios-floating-icon">🍴</div>
                    <strong>Nutrition Expert</strong>
                    <span>Analyzes calories, macros, and nutrition quality.</span>
                  </div>
                  <div class="nutrios-floating-agent nutrios-agent-meal">
                    <div class="nutrios-floating-icon">📖</div>
                    <strong>Meal Planner</strong>
                    <span>Creates meal ideas and planning tips.</span>
                  </div>
                  <div class="nutrios-floating-agent nutrios-agent-habit">
                    <div class="nutrios-floating-icon">⚡</div>
                    <strong>Habit Coach</strong>
                    <span>Builds sustainable habits and motivation.</span>
                  </div>
                  <div class="nutrios-floating-agent nutrios-agent-health">
                    <div class="nutrios-floating-icon">✓</div>
                    <strong>Health Reviewer</strong>
                    <span>Reviews safety, clarity, and final guidance.</span>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def _stage_index(stage: str) -> int:
    return STAGE_ORDER.index(stage) if stage in STAGE_ORDER else 0


def _go_to_stage(stage: str) -> None:
    if stage in STAGE_ORDER:
        st.session_state[SESSION_STAGE] = stage
        st.rerun()


def _stage_is_ready(stage: str) -> bool:
    if stage in {STAGE_WELCOME, STAGE_PROFILE}:
        return True
    if stage == STAGE_BRIEF:
        return isinstance(st.session_state.get(SESSION_PROFILE), dict)
    if stage == STAGE_WORKSPACE:
        return isinstance(st.session_state.get(SESSION_PROFILE), dict)
    if stage == STAGE_RESULTS:
        return isinstance(st.session_state.get(SESSION_RESULT), dict)
    return False


def _render_stepper() -> None:
    active_stage = str(st.session_state.get(SESSION_STAGE) or STAGE_WELCOME)
    active_index = _stage_index(active_stage)
    cols = st.columns(len(STAGE_ORDER))
    for index, (col, stage) in enumerate(zip(cols, STAGE_ORDER), start=1):
        marker = "✓" if index - 1 < active_index else str(index)
        label = f"{marker} {STAGE_LABELS[stage]}"
        is_active = stage == active_stage
        is_previous = index - 1 < active_index
        can_click = is_previous and _stage_is_ready(stage)
        with col:
            if st.button(
                label,
                key=f"stepper_nav_{stage}",
                type="primary" if is_active else "secondary",
                disabled=not can_click,
                use_container_width=True,
            ):
                _go_to_stage(stage)


def _render_profile_input() -> None:
    payload = render_profile_form(st.session_state.get(SESSION_PROFILE))
    if payload is not None:
        st.session_state[SESSION_PROFILE] = payload
        st.session_state[SESSION_RESULT] = None
        st.session_state[SESSION_ERROR] = None
        st.session_state[SESSION_STAGE] = STAGE_BRIEF
        st.rerun()


def _format_list(value: object) -> str:
    if isinstance(value, list) and value:
        return ", ".join(str(item) for item in value)
    return "None"


def _profile_stat_card(label: str, value: object, helper: object, value_style: str = "") -> str:
    style_attr = f' style="{value_style}"' if value_style else ""
    return (
        f'<div class="nutrios-stat-card"><p class="nutrios-stat-label">{label}</p>'
        f'<p class="nutrios-stat-value"{style_attr}>{value}</p>'
        f'<span class="nutrios-stat-helper">{helper}</span></div>'
    )


def _render_profile_brief() -> None:
    payload = st.session_state.get(SESSION_PROFILE)
    if not isinstance(payload, dict):
        st.session_state[SESSION_STAGE] = STAGE_PROFILE
        st.rerun()

    
    st.markdown(
        '<p class="nutrios-form-intro">Review the profile NutriOS will send to the backend AI crew.</p>',
        unsafe_allow_html=True,
    )
    body_profile = f"{payload.get('age', '—')} · {payload.get('gender', '—')} · {payload.get('height_cm', '—')} cm · {payload.get('weight_kg', '—')} kg"
    restrictions = []
    for key in ("allergies", "dietary_restrictions", "disliked_foods"):
        value = payload.get(key)
        if isinstance(value, list) and value:
            restrictions.extend(str(item) for item in value)

    st.markdown(
        '<div class="nutrios-stat-grid">'
        + _profile_stat_card("Goal", payload.get("goal", "—"), "primary target")
        + _profile_stat_card("Activity", payload.get("activity_level", "—"), "activity level")
        + _profile_stat_card("Body profile", body_profile, "baseline inputs", "font-size:1.1rem;line-height:1.35;")
        + _profile_stat_card("Plan duration", f'{payload.get("plan_days", "—")} days', "meal plan range")
        + _profile_stat_card("Meals per day", payload.get("meals_per_day", "—"), f'{payload.get("cooking_time", "—")} cooking')
        + _profile_stat_card("Restrictions", _format_list(restrictions), "allergies, dislikes, diet", "font-size:1.1rem;line-height:1.35;")
        + "</div>",
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([1, 1])
    with c1:
        if st.button("Back to Profile", key="back_to_profile_btn", type="secondary", use_container_width=True):
            st.session_state[SESSION_STAGE] = STAGE_PROFILE
            st.rerun()
    with c2:
        if st.button("Run AI Crew Analysis", key="run_ai_crew_btn", type="primary", use_container_width=True):
            st.session_state[SESSION_STAGE] = STAGE_WORKSPACE
            st.rerun()


def _initial_agent_workspace_state() -> dict[str, dict[str, str]]:
    return {
        "nutrition_expert": {
            "icon": "🍴",
            "role": "Nutrition Expert",
            "task": "Reviews calories, macros, and nutrition quality.",
            "status": "Waiting",
            "text": "",
        },
        "meal_planner": {
            "icon": "📖",
            "role": "Meal Planner",
            "task": "Builds meal ideas and planning guidance.",
            "status": "Waiting",
            "text": "",
        },
        "habit_coach": {
            "icon": "⚡",
            "role": "Habit Coach",
            "task": "Supports consistency and habit formation.",
            "status": "Waiting",
            "text": "",
        },
        "health_reviewer": {
            "icon": "✓",
            "role": "Health Reviewer",
            "task": "Checks safety, clarity, and final guidance.",
            "status": "Waiting",
            "text": "",
        },
    }


def _run_analysis_fallback(payload: dict, reason: str) -> None:
    st.warning(f"Streaming unavailable; falling back to the standard API call. Reason: {reason}")
    result = post_agent_analysis(payload)
    if result.ok and result.data is not None:
        st.session_state[SESSION_RESULT] = result.data
        st.session_state[SESSION_ERROR] = None
    else:
        st.session_state[SESSION_RESULT] = None
        st.session_state[SESSION_ERROR] = result.error or "Unknown API error."


def _run_analysis(payload: dict) -> None:
    agent_state = _initial_agent_workspace_state()
    final_response = None
    workspace_slot = st.empty()

    def render_live_workspace(activity_message: str) -> None:
        live_statuses = {agent_id: state.get("status", "Waiting") for agent_id, state in agent_state.items()}
        with workspace_slot.container():
            render_ai_crew_workspace(
                result=None,
                on_back_to_brief=lambda: None,
                on_view_final_plan=lambda: None,
                live_agent_statuses=live_statuses,
                activity_message_override=activity_message,
                show_actions=False,
            )

    render_live_workspace("Connecting to your AI nutrition crew...")

    try:
        for event in stream_agent_analysis(payload):
            event_name = event.get("event")
            data = event.get("data") if isinstance(event.get("data"), dict) else {}
            activity_message = "AI crew collaborating..."
            if event_name == "status":
                step = str(data.get("step") or "Processing")
                activity_message = f"{step}..."
            elif event_name == "agent_status":
                agent_id = str(data.get("agent") or "")
                if agent_id in agent_state:
                    agent_state[agent_id]["status"] = str(data.get("status") or "Streaming")
                    activity_message = f"{agent_state[agent_id]['role']} is {agent_state[agent_id]['status'].lower()}..."
            elif event_name == "agent_chunk":
                agent_id = str(data.get("agent") or "")
                if agent_id in agent_state:
                    agent_state[agent_id]["status"] = "Streaming"
                    agent_state[agent_id]["text"] += str(data.get("text") or "")
                    activity_message = f"{agent_state[agent_id]['role']} is generating guidance..."
            elif event_name == "agent_complete":
                agent_id = str(data.get("agent") or "")
                if agent_id in agent_state:
                    agent_state[agent_id]["status"] = "Complete"
                    activity_message = f"{agent_state[agent_id]['role']} completed its analysis."
            elif event_name == "agent_error":
                agent_id = str(data.get("agent") or "")
                if agent_id in agent_state:
                    agent_state[agent_id]["status"] = "Error"
                    agent_state[agent_id]["text"] += f"\n\nError: {data.get('message') or 'Agent failed.'}"
                    activity_message = f"{agent_state[agent_id]['role']} needs review."
            elif event_name == "final":
                final_response = data
                for agent_id in agent_state:
                    if isinstance(final_response.get(agent_id), dict) and agent_state[agent_id]["status"] != "Error":
                        agent_state[agent_id]["status"] = "Complete"
                activity_message = "Analysis complete"

            render_live_workspace(activity_message)
    except Exception as exc:
        _run_analysis_fallback(payload, str(exc))
        return

    if isinstance(final_response, dict):
        st.session_state[SESSION_RESULT] = final_response
        st.session_state[SESSION_ERROR] = None
    else:
        _run_analysis_fallback(payload, "Streaming completed without a final structured response.")


def _render_workspace() -> None:
    payload = st.session_state.get(SESSION_PROFILE)
    if not isinstance(payload, dict):
        st.session_state[SESSION_STAGE] = STAGE_PROFILE
        st.rerun()

    # Forcefully hide any leftover elements from STAGE_BRIEF to prevent ghosting during streaming
    st.markdown("""
        <style>
        .nutrios-profile-title, .nutrios-profile-subtitle, .nutrios-form-intro, .nutrios-stat-grid, .nutrios-profile-card-marker, .st-key-back_to_profile_btn, .st-key-run_ai_crew_btn {
            display: none !important;
        }
        </style>
    """, unsafe_allow_html=True)

    if st.session_state.get(SESSION_RESULT) is None and st.session_state.get(SESSION_ERROR) is None:
        _run_analysis(payload)
        st.rerun()

    error = st.session_state.get(SESSION_ERROR)
    result = st.session_state.get(SESSION_RESULT)
    
    if error:
        st.error(error)
        # Still show the workspace even with error
        render_ai_crew_workspace(
            result=result,
            on_back_to_brief=lambda: _go_to_stage(STAGE_BRIEF),
            on_view_final_plan=lambda: _go_to_stage(STAGE_RESULTS),
        )
    elif isinstance(result, dict):
        render_ai_crew_workspace(
            result=result,
            on_back_to_brief=lambda: _go_to_stage(STAGE_BRIEF),
            on_view_final_plan=lambda: _go_to_stage(STAGE_RESULTS),
        )
    else:
        st.info("Waiting for the AI crew response.")
        render_ai_crew_workspace(
            result=None,
            on_back_to_brief=lambda: _go_to_stage(STAGE_BRIEF),
            on_view_final_plan=lambda: _go_to_stage(STAGE_RESULTS),
        )


def _render_final_results() -> None:
    result = st.session_state.get(SESSION_RESULT)
    if not isinstance(result, dict):
        st.session_state[SESSION_STAGE] = STAGE_WORKSPACE
        st.rerun()
    render_results(result, on_back_to_workspace=lambda: _go_to_stage(STAGE_WORKSPACE))


def _render_sidebar() -> None:
    with st.sidebar:
        st.markdown('<p class="nutrios-sidebar-logo">NutriOS</p>', unsafe_allow_html=True)
        st.markdown(
            '<span class="nutrios-status-pill"><span class="nutrios-status-dot"></span>Backend configured</span>',
            unsafe_allow_html=True,
        )
        st.divider()
        st.caption(f"{API_BASE_URL}{AGENT_ANALYSIS_PATH}")
        if st.button("Reset MVP flow", use_container_width=True):
            st.session_state[SESSION_RESULT] = None
            st.session_state[SESSION_ERROR] = None
            st.session_state[SESSION_PROFILE] = None
            st.session_state[SESSION_SELECTED_AGENT] = "nutrition_expert"
            st.session_state[SESSION_STAGE] = STAGE_WELCOME
            st.rerun()


def main() -> None:
    _setup_page()
    _render_sidebar()

    if SESSION_RESULT not in st.session_state:
        st.session_state[SESSION_RESULT] = None
    if SESSION_ERROR not in st.session_state:
        st.session_state[SESSION_ERROR] = None
    if SESSION_PROFILE not in st.session_state:
        st.session_state[SESSION_PROFILE] = None
    if SESSION_STAGE not in st.session_state:
        st.session_state[SESSION_STAGE] = STAGE_WELCOME
    if SESSION_SELECTED_AGENT not in st.session_state:
        st.session_state[SESSION_SELECTED_AGENT] = "nutrition_expert"

    if st.session_state.get(SESSION_STAGE) != STAGE_WELCOME:
        _render_stepper()

    stage = st.session_state.get(SESSION_STAGE)
    if stage == STAGE_WELCOME:
        _render_welcome()
    elif stage == STAGE_PROFILE:
        _render_profile_input()
    elif stage == STAGE_BRIEF:
        _render_profile_brief()
    elif stage == STAGE_WORKSPACE:
        _render_workspace()
    elif stage == STAGE_RESULTS:
        _render_final_results()
    else:
        st.session_state[SESSION_STAGE] = STAGE_WELCOME
        st.rerun()


main()
