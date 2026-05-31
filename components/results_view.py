from __future__ import annotations

import html
from typing import Any

import streamlit as st


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _render_bullets(items: Any, empty: str = "No items returned.") -> list[str]:
    rows = [str(item) for item in _as_list(items) if str(item).strip()]
    if not rows:
        return [empty]
    return rows


def _format_list(value: object) -> str:
    if isinstance(value, list) and value:
        return ", ".join(str(item) for item in value)
    return "None"


def _stat_card(label: str, value: Any, helper: Any = "—") -> str:
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value if value is not None else "—"))
    safe_helper = html.escape(str(helper if helper is not None else "—"))
    return (
        '<div class="nutrios-stat-card">'
        f'<p class="nutrios-stat-label">{safe_label}</p>'
        f'<p class="nutrios-stat-value">{safe_value}</p>'
        f'<span class="nutrios-stat-helper">{safe_helper}</span>'
        "</div>"
    )


def _render_agent_errors(data: dict[str, Any]) -> None:
    pipeline_error = data.get("pipeline_error")
    if pipeline_error:
        st.warning(f"{pipeline_error}")

    agent_errors = _as_dict(data.get("agent_errors"))
    if agent_errors:
        with st.expander("Crew Review Notes", expanded=True):
            for agent_id, message in agent_errors.items():
                agent_name = str(agent_id).replace("_", " ").replace("agent", "").title().strip()
                st.markdown(f"- **{agent_name}:** {message}")


def _get_plan_status(data: dict[str, Any]) -> str:
    """Derive plan status from health reviewer or absence of errors."""
    if data.get("pipeline_error"):
        return "Review Needed"
    
    agent_errors = _as_dict(data.get("agent_errors"))
    if agent_errors:
        return "Partial"
    
    reviewer = _as_dict(data.get("health_reviewer"))
    if reviewer:
        return "Ready"
    
    return "Processing"


def _format_nutrition_expert(data: dict[str, Any]) -> dict[str, Any]:
    """Format nutrition expert data for display."""
    expert = _as_dict(data.get("nutrition_expert"))
    
    return {
        "has_content": bool(expert),
        "summary": " ".join(_render_bullets(expert.get("macro_quality_notes", []), empty="")),
        "calorie_analysis": f"{data.get('recommended_daily_calories', '—')} kcal/day target",
        "macro_balance": (
            f"Protein: {data.get('macros', {}).get('protein_g', '—')}g, "
            f"Carbs: {data.get('macros', {}).get('carbs_g', '—')}g, "
            f"Fat: {data.get('macros', {}).get('fat_g', '—')}g"
        ),
        "nutrition_quality": " ".join(_render_bullets(expert.get("balance_and_food_quality_tips", []), empty="")),
        "recommendations": _render_bullets(expert.get("macro_quality_notes", []), empty=""),
        "what_i_provided": [
            "Calorie & macro targets",
            "Macro distribution",
            "Nutrition quality analysis",
            "Food preference alignment",
        ],
    }


def _format_meal_planner(data: dict[str, Any]) -> dict[str, Any]:
    """Format meal planner data for display."""
    planner = _as_dict(data.get("meal_planner"))
    
    meal_ideas = _render_bullets(planner.get("meal_ideas", []), empty="No meal ideas available.")
    planning_tips = _render_bullets(planner.get("planning_tips", []), empty="No planning tips available.")
    
    multi_day_plan = _as_list(planner.get("multi_day_plan"))
    daily_plan = []
    if multi_day_plan:
        first_day = _as_dict(multi_day_plan[0])
        daily_plan = _render_bullets(first_day.get("meals", []), empty="No daily plan available.")
    
    weekly_preview = ""
    if multi_day_plan:
        weekly_preview = f"Multi-day plan with {len(multi_day_plan)} days"
    
    return {
        "daily_plan": daily_plan,
        "has_content": bool(planner),
        "meal_structure": f"{data.get('meals_per_day', '—')} meals per day",
        "meal_ideas": meal_ideas,
        "weekly_direction": weekly_preview,
        "practical_suggestions": planning_tips,
        "what_i_provided": [
            "Meal structure & timing",
            "Meal ideas",
            "Example day preview",
            "Weekly direction",
        ],
    }


def _format_habit_coach(data: dict[str, Any]) -> dict[str, Any]:
    """Format habit coach data for display."""
    habit = _as_dict(data.get("habit_coach"))
    
    strategies = _render_bullets(habit.get("habit_strategies", []), empty="No strategies available.")
    sustainability = _render_bullets(habit.get("sustainability_and_consistency", []), empty="No sustainability notes available.")
    motivation = str(habit.get("motivation_message") or "").strip()
    
    return {
        "has_content": bool(habit),
        "consistency_strategy": " ".join(strategies),
        "hydration_activity": "Focus on consistent daily habits and gradual improvement",
        "motivation_guidance": motivation or "Stay consistent and celebrate small wins",
        "sustainable_habits": " ".join(sustainability),
        "what_i_provided": [
            "Daily habit plan",
            "Hydration/activity guidance",
            "Consistency framework",
            "Motivational guidance",
        ],
    }


def _format_health_reviewer(data: dict[str, Any]) -> dict[str, Any]:
    """Format health reviewer data for display."""
    reviewer = _as_dict(data.get("health_reviewer"))
    
    safety_notes = _render_bullets(reviewer.get("safety_and_clarity_notes", []), empty="No safety notes available.")
    highlights = _render_bullets(reviewer.get("approved_highlights", []), empty="No highlights available.")
    summary = str(reviewer.get("client_summary") or "").strip()
    
    return {
        "has_content": bool(reviewer),
        "safety_notes": safety_notes,
        "validation_summary": " ".join(highlights),
        "dietary_restrictions_alignment": "Checked against your dietary restrictions and allergies",
        "health_considerations": " ".join(safety_notes),
        "final_summary": summary,
        "what_i_provided": [
            "Safety & risk assessment",
            "Restriction alignment",
            "Health considerations",
            "Final validation & notes",
        ],
    }


def _build_final_summary(data: dict[str, Any]) -> str:
    """Build final summary from health reviewer or agent outputs."""
    reviewer = _format_health_reviewer(data)
    
    if reviewer["final_summary"]:
        return reviewer["final_summary"]
    
    # Generate frontend-only summary from agent outputs
    parts = []
    
    nutrition = _format_nutrition_expert(data)
    if nutrition["has_content"]:
        parts.append(f"Nutrition analysis complete with {nutrition['calorie_analysis']}.")
    
    meal = _format_meal_planner(data)
    if meal["has_content"]:
        parts.append(f"Meal planning ready with {meal['meal_structure']}.")
    
    habit = _format_habit_coach(data)
    if habit["has_content"]:
        parts.append("Habit strategies provided for sustainable progress.")
    
    if reviewer["has_content"]:
        parts.append("Safety review completed.")
    
    return " ".join(parts) if parts else "Your AI nutrition crew has analyzed your profile and prepared personalized recommendations."


def _bullets_html(items: Any, empty: str = "No guidance available yet.") -> str:
    rows = _render_bullets(items, empty=empty)[:6]
    return "".join(f"<li>{html.escape(str(item))}</li>" for item in rows)


def _value_html(value: Any, empty: str = "No guidance available yet.") -> str:
    if isinstance(value, list):
        return f"<ul>{_bullets_html(value, empty=empty)}</ul>"
    text = str(value or "").strip()
    return f"<p>{html.escape(text or empty)}</p>"


def _render_agent_contribution_card(
    icon: str,
    title: str,
    subtitle: str,
    content: dict[str, Any],
) -> None:
    """Render a single agent contribution card."""
    if title == "Nutrition Expert":
        sections = [
            ("Calorie Analysis", content.get("calorie_analysis")),
            ("Macro Balance", content.get("macro_balance")),
            ("Nutrition Quality", content.get("nutrition_quality")),
            ("Recommendations", content.get("recommendations")),
        ]
    elif title == "Meal Planner":
        sections = [
            ("Meal Ideas", content.get("meal_ideas")),
            ("Weekly Structure", content.get("weekly_direction") or content.get("meal_structure")),
            ("First day plan", content.get("daily_plan")),
            ("Practical Guidance", content.get("practical_suggestions")),
        ]
    elif title == "Habit Coach":
        sections = [
            ("Consistency Strategy", content.get("consistency_strategy")),
            ("Hydration & Activity", content.get("hydration_activity")),
            ("Sustainable Habits", content.get("sustainable_habits")),
            ("Motivational Guidance", content.get("motivation_guidance")),
        ]
    else:
        sections = [
            ("Safety Notes", content.get("safety_notes")),
            ("Restriction Alignment", content.get("dietary_restrictions_alignment")),
            ("Validation Summary", content.get("validation_summary")),
            ("Health Considerations", content.get("health_considerations")),
        ]

    status = "Complete" if content.get("has_content") else "Pending"
    section_html = "".join(
        f"""
        <div class="nutrios-report-detail">
            <h4>{html.escape(label)}</h4>
            {_value_html(value)}
        </div>
        """
        for label, value in sections
    )

    st.markdown(
        f"""
        <section class="nutrios-agent-contribution-card">
            <div class="nutrios-agent-contribution-header">
                <div class="nutrios-agent-contribution-icon">{icon}</div>
                <div>
                    <h3 class="nutrios-agent-contribution-title">{html.escape(title)}</h3>
                    <p class="nutrios-agent-contribution-subtitle">{html.escape(subtitle)}</p>
                </div>
                <span class="nutrios-report-status">{status}</span>
            </div>
            <div class="nutrios-report-detail-grid">{section_html}</div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def _render_results_css() -> None:
    st.markdown(
        """
        <style>
        .nutrios-report-shell {
            max-width: 1280px;
            margin: 0 auto;
        }

        .nutrios-report-header {
            display: grid;
            grid-template-columns: minmax(0, 1fr) auto;
            gap: 1.5rem;
            align-items: center;
            margin-bottom: 1.5rem;
            padding: clamp(1.25rem, 2vw, 2rem);
            border: 1px solid rgba(255,255,255,0.68);
            border-radius: 32px;
            background:
                radial-gradient(circle at 86% 14%, rgba(167, 139, 250, 0.18), transparent 28%),
                radial-gradient(circle at 8% 12%, rgba(111, 230, 201, 0.17), transparent 34%),
                linear-gradient(135deg, rgba(255,255,255,0.86), rgba(246,248,252,0.74));
            box-shadow: 0 18px 50px rgba(68, 77, 136, 0.09);
        }

        .nutrios-report-orb {
            width: 132px;
            height: 132px;
            border-radius: 999px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 3rem;
            color: #6b4cf6;
            background: linear-gradient(145deg, rgba(255,255,255,0.95), rgba(239,244,255,0.82));
            border: 1px solid rgba(167,139,250,0.22);
            box-shadow: 0 0 0 16px rgba(167,139,250,0.06), 0 20px 54px rgba(68,77,136,0.12);
        }
        
        .nutrios-report-title {
            font-size: 2rem;
            font-weight: 800;
            color: #2c366f;
            margin: 0 0 0.5rem 0;
            letter-spacing: -0.03em;
        }
        
        .nutrios-report-subtitle {
            font-size: 1rem;
            color: #5c6178;
            margin: 0;
        }

        .nutrios-report-kicker-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.55rem;
            margin-top: 1rem;
        }

        .nutrios-report-kicker {
            border-radius: 999px;
            padding: 0.38rem 0.7rem;
            font-size: 0.72rem;
            font-weight: 750;
            color: #2c366f;
            background: rgba(255,255,255,0.72);
            border: 1px solid rgba(68,77,136,0.10);
        }
        
        .nutrios-agent-contribution-card {
            border: 1px solid rgba(68, 77, 136, 0.1);
            border-radius: 24px;
            padding: 1.5rem;
            background: linear-gradient(135deg, rgba(255,255,255,0.95), rgba(246,248,252,0.92));
            box-shadow: 0 10px 30px rgba(68, 77, 136, 0.08);
            margin-bottom: 1.5rem;
        }

        .nutrios-report-section-heading {
            margin: 2rem 0 1rem;
        }

        .nutrios-report-section-heading h2 {
            margin: 0 0 0.25rem;
            color: #2c366f;
            font-size: 1.35rem;
            letter-spacing: -0.03em;
        }

        .nutrios-report-section-heading p {
            margin: 0;
            color: #6c7188;
        }
        
        .nutrios-agent-contribution-header {
            display: flex;
            align-items: center;
            gap: 1rem;
            margin-bottom: 1.25rem;
        }

        .nutrios-agent-contribution-header > div:nth-child(2) {
            flex: 1;
        }
        
        .nutrios-agent-contribution-icon {
            width: 56px;
            height: 56px;
            border-radius: 16px;
            background: linear-gradient(135deg, rgba(111, 230, 201, 0.2), rgba(167, 139, 250, 0.15));
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.75rem;
        }
        
        .nutrios-agent-contribution-title {
            font-size: 1.25rem;
            font-weight: 800;
            color: #2c366f;
            margin: 0 0 0.25rem 0;
            letter-spacing: -0.02em;
        }
        
        .nutrios-agent-contribution-subtitle {
            font-size: 0.9rem;
            color: #5c6178;
            margin: 0;
        }

        .nutrios-report-status {
            margin-left: auto;
            border-radius: 999px;
            padding: 0.35rem 0.65rem;
            font-size: 0.7rem;
            font-weight: 800;
            color: #0d7a66;
            background: rgba(111,230,201,0.14);
            border: 1px solid rgba(111,230,201,0.30);
        }

        .nutrios-report-detail-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.9rem;
        }

        .nutrios-report-detail {
            border: 1px solid rgba(68,77,136,0.08);
            border-radius: 18px;
            padding: 1rem;
            background: rgba(255,255,255,0.66);
        }

        .nutrios-report-detail h4 {
            margin: 0 0 0.55rem;
            color: #2c366f;
            font-size: 0.86rem;
            letter-spacing: -0.01em;
        }

        .nutrios-report-detail p,
        .nutrios-report-detail li {
            color: #5c6178;
            font-size: 0.88rem;
            line-height: 1.55;
        }

        .nutrios-report-detail ul {
            margin: 0;
            padding-left: 1.05rem;
        }
        
        .nutrios-final-summary-card {
            border: 1px solid rgba(68, 77, 136, 0.1);
            border-radius: 24px;
            padding: 1.5rem;
            background: linear-gradient(135deg, rgba(111, 230, 201, 0.08), rgba(167, 139, 250, 0.05));
            box-shadow: 0 10px 30px rgba(68, 77, 136, 0.08);
            margin: 1.5rem 0;
        }
        
        .nutrios-final-summary-title {
            font-size: 1.15rem;
            font-weight: 800;
            color: #2c366f;
            margin: 0 0 1rem 0;
        }
        
        .nutrios-final-summary-content {
            font-size: 1rem;
            color: #5c6178;
            line-height: 1.6;
        }
        
        .nutrios-report-actions {
            display: flex;
            gap: 1rem;
            margin-top: 2rem;
            flex-wrap: wrap;
        }
        
        @media (max-width: 768px) {
            .nutrios-report-header {
                grid-template-columns: 1fr;
                text-align: left;
            }

            .nutrios-report-orb {
                width: 104px;
                height: 104px;
            }

            .nutrios-report-title {
                font-size: 1.5rem;
            }
            
            .nutrios-agent-contribution-header {
                flex-direction: column;
                text-align: center;
            }

            .nutrios-report-status {
                margin-left: 0;
            }

            .nutrios-report-detail-grid {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_results(data: dict[str, Any], on_back_to_workspace: callable) -> None:
    """Render the Final AI Wellness Report (Stage 5)."""
    if not isinstance(data, dict):
        st.error("No valid analysis result is available.")
        return
    
    # Add CSS for the report layout
    _render_results_css()
    
    # Render any errors
    _render_agent_errors(data)

    bmi = _as_dict(data.get("bmi"))
    macros = _as_dict(data.get("macros"))
    profile = _as_dict(data.get("profile", {}))
    goal = profile.get("goal", "Personalized")
    duration = profile.get("plan_days") or data.get("plan_days") or "Flexible"
    meals_per_day = profile.get("meals_per_day") or data.get("meals_per_day") or "—"
    
    # Page header
    st.markdown(
        f"""
        <div class="nutrios-report-header">
            <div>
                <h1 class="nutrios-report-title">Your Personalized AI Wellness Report</h1>
                <p class="nutrios-report-subtitle">Generated by your AI nutrition crew.</p>
                <div class="nutrios-report-kicker-row">
                    <span class="nutrios-report-kicker">Goal: {html.escape(str(goal))}</span>
                    <span class="nutrios-report-kicker">Duration: {html.escape(str(duration))} days</span>
                    <span class="nutrios-report-kicker">Plan Type: Balanced</span>
                </div>
            </div>
            <div class="nutrios-report-orb">☑</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # Top metric cards
    st.markdown(
        '<div class="nutrios-stat-grid">'
        + _stat_card("Daily Calories", data.get("recommended_daily_calories", "—"), "target kcal/day")
        + _stat_card("Macros", f"{macros.get('protein_g', '—')}g / {macros.get('carbs_g', '—')}g / {macros.get('fat_g', '—')}g", "protein / carbs / fat")
        + _stat_card("BMI / Goal", f"{bmi.get('value', '—')} ({bmi.get('category', '—')})", profile.get("goal", "maintain"))
        + _stat_card("Plan Status", _get_plan_status(data), f"{meals_per_day} meals/day")
        + "</div>",
        unsafe_allow_html=True,
    )
    
    st.markdown(
        """
        <div class="nutrios-report-section-heading">
            <h2>AI Crew Contributions</h2>
            <p>See how each agent analyzed your data and contributed to your personalized plan.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _render_agent_contribution_card(
        icon="🍴",
        title="Nutrition Expert",
        subtitle="Calorie & macro analysis",
        content=_format_nutrition_expert(data),
    )
    
    _render_agent_contribution_card(
        icon="📖",
        title="Meal Planner",
        subtitle="Meal ideas & structure",
        content=_format_meal_planner(data),
    )
    
    _render_agent_contribution_card(
        icon="⚡",
        title="Habit Coach",
        subtitle="Consistency & motivation",
        content=_format_habit_coach(data),
    )
    
    _render_agent_contribution_card(
        icon="✓",
        title="Health Reviewer",
        subtitle="Safety & validation",
        content=_format_health_reviewer(data),
    )
    
    # Final Summary
    final_summary = _build_final_summary(data)
    st.markdown(
        f"""
        <div class="nutrios-final-summary-card">
            <h3 class="nutrios-final-summary-title">Final Summary</h3>
            <p class="nutrios-final-summary-content">{html.escape(final_summary)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # Bottom actions
    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
    with col1:
        if st.button("Back to AI Crew", type="secondary", use_container_width=True):
            on_back_to_workspace()
    
    with col2:
        if st.button("Export Report", type="secondary", use_container_width=True):
            st.toast("Coming soon")
    
    with col3:
        if st.button("Regenerate Plan", type="secondary", use_container_width=True):
            st.toast("Coming soon")
    
    with col4:
        if st.button("Start My Plan", type="primary", use_container_width=True):
            st.toast("Coming soon")
