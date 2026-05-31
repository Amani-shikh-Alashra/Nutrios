"""AI Crew Workspace — cinematic orchestration experience with real backend data."""

from __future__ import annotations

import html
from typing import Any

import streamlit as st


def _get_agent_status(result: dict[str, Any] | None, agent_key: str, error_keys: tuple[str, ...]) -> tuple[str, str, int]:
    """
    Derive agent status from backend response.
    
    Returns:
        tuple: (status_label, status_class, progress_percentage)
        - status_label: "Complete", "In Progress", "Error", "Waiting"
        - status_class: CSS class for styling
        - progress_percentage: 0-100
    """
    if not isinstance(result, dict):
        if agent_key == "nutrition_expert":
            return "In Progress", "in-progress", 45
        if agent_key == "meal_planner":
            return "Reviewing", "reviewing", 66
        if agent_key == "habit_coach":
            return "In Progress", "in-progress", 38
        return "Validating", "validating", 58
    
    # Check for agent-specific errors
    agent_errors = result.get("agent_errors", {})
    if isinstance(agent_errors, dict):
        for error_key in error_keys:
            if error_key in agent_errors:
                return "Error", "error", 0
    
    # Check for agent output
    agent_data = result.get(agent_key)
    if isinstance(agent_data, dict) and agent_data:
        return "Complete", "complete", 100
    
    # Check for global pipeline error
    if result.get("pipeline_error"):
        return "Error", "error", 0
    
    # Response exists but no agent output yet
    return "In Progress", "in-progress", 50


def _get_activity_message(result: dict[str, Any] | None) -> str:
    """Generate a short, elegant activity message based on agent states."""
    if not isinstance(result, dict):
        return "Initializing..."
    
    agent_states = {
        "nutrition_expert": _get_agent_status(result, "nutrition_expert", ("nutrition_expert", "nutrition_expert_agent")),
        "meal_planner": _get_agent_status(result, "meal_planner", ("meal_planner", "meal_planner_agent")),
        "habit_coach": _get_agent_status(result, "habit_coach", ("habit_coach", "habit_coach_agent")),
        "health_reviewer": _get_agent_status(result, "health_reviewer", ("health_reviewer", "health_reviewer_agent")),
    }
    
    # Find the first agent that's "In Progress"
    for agent_name, (status, _, _) in agent_states.items():
        if status == "In Progress":
            agent_labels = {
                "nutrition_expert": "Nutrition Expert",
                "meal_planner": "Meal Planner",
                "habit_coach": "Habit Coach",
                "health_reviewer": "Health Reviewer",
            }
            return f"{agent_labels[agent_name]} analyzing..."
    
    # If all complete, show completion message
    if all(status == "Complete" for status, _, _ in agent_states.values()):
        return "Analysis complete"
    
    # Default message
    return "AI crew collaborating..."


def _has_usable_analysis(result: dict[str, Any] | None) -> bool:
    """Check if the analysis has usable data for the final plan."""
    if not isinstance(result, dict):
        return False
    
    # Check if at least one agent has output
    for agent_key in ["nutrition_expert", "meal_planner", "habit_coach", "health_reviewer"]:
        agent_data = result.get(agent_key)
        if isinstance(agent_data, dict) and agent_data:
            return True
    
    return False


def _status_class_for_label(status: str) -> str:
    normalized = status.strip().lower().replace("_", " ").replace("-", " ")
    if normalized == "complete":
        return "complete"
    if normalized == "error":
        return "error"
    if normalized in {"streaming", "running", "in progress", "processing"}:
        return "in-progress"
    if normalized == "reviewing":
        return "reviewing"
    if normalized == "validating":
        return "validating"
    return "waiting"


def _progress_for_label(status: str) -> int:
    normalized = status.strip().lower().replace("_", " ").replace("-", " ")
    if normalized == "complete":
        return 100
    if normalized == "error":
        return 0
    if normalized in {"streaming", "running", "in progress", "processing"}:
        return 58
    if normalized == "reviewing":
        return 72
    if normalized == "validating":
        return 84
    return 8


def _render_workspace_css() -> None:
    st.markdown(
        f"""
        <style>
        div[data-testid="stVerticalBlock"] > div:has(.nutrios-crew-workspace-marker) {{
            gap: 0.35rem;
        }}

        /* Apply the workspace styling to the Streamlit container */
        div[data-testid="stVerticalBlock"]:has(> div > div > .nutrios-crew-workspace-marker) {{
            width: 100%;
            min-height: 680px;
            box-sizing: border-box;
            margin: 0rem 0 1rem;
            padding: clamp(1rem, 2vw, 1.5rem);
            border: 1px solid rgba(255, 255, 255, 0.68);
            border-radius: 32px;
            background:
                radial-gradient(circle at 50% 45%, rgba(111, 230, 201, 0.13), transparent 30%),
                radial-gradient(circle at 16% 18%, rgba(167, 139, 250, 0.12), transparent 28%),
                radial-gradient(circle at 86% 78%, rgba(68, 77, 136, 0.08), transparent 30%),
                linear-gradient(135deg, #ffffff, #f6f8fc);
            box-shadow: 0 18px 52px rgba(68, 77, 136, 0.09);
            overflow: hidden;
        }}

        /* Fix spacing in the Streamlit columns block */
        div[data-testid="stHorizontalBlock"]:has(.nutrios-crew-workspace-marker) {{
            gap: clamp(1rem, 2vw, 1.5rem);
            align-items: center;
            justify-content: center;
        }}

        .nutrios-agent-column {{
            display: grid;
            gap: 1rem;
        }}

        .nutrios-agent-card {{
            width: 100%;
            border: 1px solid rgba(255, 255, 255, 0.86);
            border-radius: 22px;
            padding: 1.4rem;
            background: rgba(255,255,255,0.80);
            box-shadow: 0 12px 34px rgba(68, 77, 136, 0.08);
            backdrop-filter: blur(14px) saturate(1.08);
            animation: nutrios-card-float 8s ease-in-out infinite;
        }}

        .nutrios-agent-card:nth-child(2) {{
            animation-delay: -2s;
        }}

        .nutrios-agent-card-header {{
            display: flex;
            align-items: center;
            gap: 0.7rem;
            margin-bottom: 0.65rem;
        }}

        .nutrios-agent-icon {{
            width: 38px;
            height: 38px;
            border-radius: 14px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background: linear-gradient(135deg, rgba(111, 230, 201, 0.18), rgba(167, 139, 250, 0.14));
            font-size: 1.15rem;
            flex: 0 0 auto;
        }}

        .nutrios-agent-name {{
            margin: 0;
            color: #2c366f;
            font-size: 1.05rem;
            font-weight: 800;
            letter-spacing: -0.02em;
        }}

        .nutrios-agent-role {{
            margin: 0 0 0.7rem;
            color: #6c7188;
            font-size: 0.9rem;
            line-height: 1.6;
        }}

        .nutrios-status-badge {{
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            padding: 0.28rem 0.65rem;
            border-radius: 999px;
            font-size: 0.68rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}

        .nutrios-status-dot {{
            width: 6px;
            height: 6px;
            border-radius: 999px;
            background: currentColor;
        }}

        .nutrios-status-badge--complete {{
            color: #0d7a66;
            background: rgba(111,230,201,0.15);
            border: 1px solid rgba(111,230,201,0.30);
        }}

        .nutrios-status-badge--in-progress {{
            color: #5b4eb5;
            background: rgba(167,139,250,0.13);
            border: 1px solid rgba(167,139,250,0.24);
        }}

        .nutrios-status-badge--reviewing {{
            color: #2155a3;
            background: rgba(77,145,255,0.12);
            border: 1px solid rgba(77,145,255,0.22);
        }}

        .nutrios-status-badge--validating {{
            color: #9a5200;
            background: rgba(255,167,38,0.12);
            border: 1px solid rgba(255,167,38,0.24);
        }}

        .nutrios-status-badge--error {{
            color: #b91c1c;
            background: rgba(255,107,107,0.10);
            border: 1px solid rgba(255,107,107,0.22);
        }}

        .nutrios-status-badge--waiting {{
            color: #5c6178;
            background: rgba(92,97,120,0.08);
            border: 1px solid rgba(92,97,120,0.16);
        }}

        .nutrios-progress-bar {{
            height: 4px;
            margin-top: 0.7rem;
            border-radius: 999px;
            background: rgba(92, 97, 120, 0.10);
            overflow: hidden;
        }}

        .nutrios-progress-fill {{
            height: 100%;
            border-radius: inherit;
            background: linear-gradient(90deg, #6fe6c9, #a78bfa);
        }}

        .nutrios-core-column {{
            min-height: 440px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 1.15rem;
            position: relative;
        }}

        .nutrios-core-orbit {{
            position: relative;
            width: min(360px, 100%);
            aspect-ratio: 1;
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        .nutrios-orbit-ring,
        .nutrios-orbit-ring-inner {{
            position: absolute;
            border-radius: 999px;
            pointer-events: none;
        }}

        .nutrios-orbit-ring {{
            inset: 0;
            border: 1px solid rgba(111,230,201,0.30);
            box-shadow: 0 0 48px rgba(111,230,201,0.13), inset 0 0 38px rgba(167,139,250,0.07);
            animation: nutrios-orbit-rotate 24s linear infinite;
        }}

        .nutrios-orbit-ring-inner {{
            inset: 18%;
            border: 1px solid rgba(167,139,250,0.22);
            animation: nutrios-orbit-rotate 18s linear infinite reverse;
        }}

        .nutrios-orbit-ring::before,
        .nutrios-orbit-ring-inner::before {{
            content: "";
            position: absolute;
            top: -3px;
            left: 50%;
            width: 6px;
            height: 6px;
            border-radius: 999px;
            background: #6fe6c9;
            box-shadow: 0 0 16px rgba(111,230,201,0.65);
        }}

        .nutrios-orbit-ring-inner::before {{
            width: 5px;
            height: 5px;
            background: #a78bfa;
        }}

        .nutrios-ai-core {{
            width: clamp(138px, 15vw, 178px);
            height: clamp(138px, 15vw, 178px);
            border-radius: 999px;
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
            z-index: 2;
            color: #444d88;
            font-size: clamp(2.8rem, 4vw, 3.8rem);
            background: linear-gradient(145deg, #ffffff, #eef4ff);
            border: 1px solid rgba(255,255,255,0.88);
            box-shadow: 0 18px 52px rgba(68,77,136,0.13), 0 0 64px rgba(111,230,201,0.16);
            animation: nutrios-core-pulse 5s ease-in-out infinite;
        }}

        .nutrios-activity-pill {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 0.45rem;
            max-width: 100%;
            padding: 0.52rem 1rem;
            border-radius: 999px;
            color: #14523f;
            background: rgba(111,230,201,0.13);
            border: 1px solid rgba(111,230,201,0.26);
            font-size: 0.82rem;
            font-weight: 750;
            text-align: center;
        }}

        .nutrios-activity-pill::before {{
            content: "";
            width: 7px;
            height: 7px;
            border-radius: 999px;
            background: #6fe6c9;
            animation: nutrios-dot-pulse 2s ease-in-out infinite;
        }}

        /* Center the button inside the Streamlit column wrapper */
        .st-key-final_plan_btn {{
            display: flex !important;
            justify-content: center !important;
            width: 100% !important;
        }}

        /* Apply original button styling directly to the Streamlit button */
        .st-key-final_plan_btn button {{
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
            width: 210px !important;
            min-height: 2.4rem !important;
            margin-top: 0.4rem !important;
            border-radius: 999px !important;
            background: #444d88 !important;
            color: white !important;
            font-size: 0.78rem !important;
            font-weight: 800 !important;
            box-shadow: 0 12px 28px rgba(68, 77, 136, 0.18) !important;
            border: none !important;
        }}

        .st-key-final_plan_btn button:disabled {{
            opacity: 0.45 !important;
            pointer-events: none !important;
            cursor: not-allowed !important;
        }}

        .nutrios-fake-btn {{
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
            width: 210px !important;
            min-height: 2.4rem !important;
            margin-top: 0.4rem !important;
            border-radius: 999px !important;
            background: #444d88 !important;
            color: white !important;
            font-size: 0.78rem !important;
            font-weight: 800 !important;
            box-shadow: 0 12px 28px rgba(68, 77, 136, 0.18) !important;
            border: none !important;
            opacity: 0.45 !important;
            cursor: not-allowed !important;
        }}

        /* Hide Streamlit ghost elements that appear below the workspace during streaming */
        div[data-testid="stVerticalBlock"]:has(> div > div > .nutrios-crew-workspace-marker) ~ div {{
            display: none !important;
        }}
        
        .st-key-final_plan_btn button p {{
            font-weight: 800 !important;
            font-size: 0.78rem !important;
            color: white !important;
        }}

        @keyframes nutrios-orbit-rotate {{
            from {{ transform: rotate(0deg); }}
            to {{ transform: rotate(360deg); }}
        }}

        @keyframes nutrios-card-float {{
            0%, 100% {{ transform: translateY(0); }}
            50% {{ transform: translateY(-5px); }}
        }}

        @keyframes nutrios-core-pulse {{
            0%, 100% {{ transform: scale(1); }}
            50% {{ transform: scale(1.025); }}
        }}

        @keyframes nutrios-dot-pulse {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.45; }}
        }}

        @media (max-width: 980px) {{
            div[data-testid="stVerticalBlock"]:has(> div > div > .nutrios-crew-workspace-marker) {{
                min-height: auto;
            }}
            
            /* Responsive order for Streamlit columns */
            div[data-testid="stHorizontalBlock"]:has(.nutrios-crew-workspace-marker) > div[data-testid="column"]:nth-child(2) {{
                order: -1;
                margin-bottom: 1.5rem;
            }}

            .nutrios-agent-column {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }}

            .nutrios-core-column {{
                min-height: 340px;
            }}

            .nutrios-core-orbit {{
                width: min(300px, 82vw);
            }}
        }}

        @media (max-width: 620px) {{
            div[data-testid="stVerticalBlock"]:has(> div > div > .nutrios-crew-workspace-marker) {{
                padding: 0.85rem;
                border-radius: 24px;
            }}

            .nutrios-agent-column {{
                grid-template-columns: 1fr;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_agent_card(agent: dict[str, Any]) -> str:
    return (
        '<div class="nutrios-agent-card">'
        '<div class="nutrios-agent-card-header">'
        f'<div class="nutrios-agent-icon">{agent["icon"]}</div>'
        f'<h4 class="nutrios-agent-name">{agent["name"]}</h4>'
        "</div>"
        f'<p class="nutrios-agent-role">{agent["role"]}</p>'
        f'<span class="nutrios-status-badge nutrios-status-badge--{agent["status_class"]}">'
        f'<span class="nutrios-status-dot"></span>{agent["status"]}'
        "</span>"
        f'<div class="nutrios-progress-bar"><div class="nutrios-progress-fill" style="width: {agent["progress"]}%"></div></div>'
        "</div>"
    )


def render_ai_crew_workspace(
    result: dict[str, Any] | None,
    on_back_to_brief: callable,
    on_view_final_plan: callable,
    *,
    live_agent_statuses: dict[str, str] | None = None,
    activity_message_override: str | None = None,
    show_actions: bool = True,
) -> None:
    """
    Render the cinematic AI Crew Workspace (Stage 4).
    
    Args:
        result: Backend analysis response from POST /api/v1/nutrition/agent-analysis
        on_back_to_brief: Callback function for "Back to Brief" button
        on_view_final_plan: Callback function for "View Final Plan" button
    """
    agents = [
        {
            "key": "nutrition_expert",
            "name": "Nutrition Expert",
            "icon": "🍴",
            "role": "Analyzes calories, macros, and nutrition quality.",
            "error_keys": ("nutrition_expert", "nutrition_expert_agent", "Nutrition Expert"),
        },
        {
            "key": "meal_planner",
            "name": "Meal Planner",
            "icon": "📖",
            "role": "Creates meal ideas and planning structure.",
            "error_keys": ("meal_planner", "meal_planner_agent", "Meal Planner"),
        },
        {
            "key": "habit_coach",
            "name": "Habit Coach",
            "icon": "⚡",
            "role": "Builds sustainable habits and consistency.",
            "error_keys": ("habit_coach", "habit_coach_agent", "Habit Coach"),
        },
        {
            "key": "health_reviewer",
            "name": "Health Reviewer",
            "icon": "✓",
            "role": "Reviews safety, clarity, and final guidance.",
            "error_keys": ("health_reviewer", "health_reviewer_agent", "Health Reviewer"),
        },
    ]

    rendered_agents = {}
    for agent in agents:
        if live_agent_statuses and agent["key"] in live_agent_statuses:
            status = str(live_agent_statuses[agent["key"]] or "Waiting")
            status_class = _status_class_for_label(status)
            progress = _progress_for_label(status)
        else:
            status, status_class, progress = _get_agent_status(result, agent["key"], agent["error_keys"])
        rendered_agents[agent["key"]] = {
            "icon": html.escape(agent["icon"]),
            "name": html.escape(agent["name"]),
            "role": html.escape(agent["role"]),
            "status": html.escape(status),
            "status_class": html.escape(status_class),
            "progress": max(0, min(100, int(progress))),
        }

    nutrition = rendered_agents["nutrition_expert"]
    meal = rendered_agents["meal_planner"]
    habit = rendered_agents["habit_coach"]
    health = rendered_agents["health_reviewer"]
    activity_message = html.escape(activity_message_override or _get_activity_message(result))
    has_analysis = _has_usable_analysis(result)

    _render_workspace_css()

    with st.container():
        st.markdown('<span class="nutrios-crew-workspace-marker" style="display:none;"></span>', unsafe_allow_html=True)
        c_gap1, c1, c2, c3, c_gap2 = st.columns([0.1, 1, 1.2, 1, 0.1])
        
        with c1:
            st.markdown(f"""
                <div class="nutrios-agent-column">
                    {_render_agent_card(nutrition)}
                    {_render_agent_card(meal)}
                </div>
            """, unsafe_allow_html=True)
            
        with c2:
            st.markdown(f"""
                <div class="nutrios-core-column">
                    <div class="nutrios-core-orbit">
                        <div class="nutrios-orbit-ring"></div>
                        <div class="nutrios-orbit-ring-inner"></div>
                        <div class="nutrios-ai-core">⌘</div>
                    </div>
                    <div class="nutrios-activity-pill">{activity_message}</div>
                </div>
            """, unsafe_allow_html=True)
            
            _, btn_col, _ = st.columns([1, 2, 1])
            with btn_col:
                if has_analysis:
                    if st.button(
                        "View Final Plan",
                        key="final_plan_btn",
                        use_container_width=True
                    ):
                        on_view_final_plan()
                else:
                    st.markdown("""
                        <div style="display: flex; justify-content: center; width: 100%;">
                            <button disabled class="nutrios-fake-btn" style="width: 100% !important;">View Final Plan</button>
                        </div>
                    """, unsafe_allow_html=True)

        with c3:
            st.markdown(f"""
                <div class="nutrios-agent-column">
                    {_render_agent_card(habit)}
                    {_render_agent_card(health)}
                </div>
            """, unsafe_allow_html=True)
