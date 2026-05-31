from __future__ import annotations

from typing import Any

import streamlit as st

PROFILE_STEP_KEY = "nutrios_profile_onboarding_step"
PROFILE_DRAFT_KEY = "nutrios_profile_onboarding_draft"


def _split_tags(text: str) -> list[str] | None:
    raw = (text or "").strip()
    if not raw:
        return None
    parts = [part.strip() for part in raw.replace("\n", ",").split(",") if part.strip()]
    return parts or None


def _index(options: list[str], value: Any, default: int) -> int:
    return options.index(value) if value in options else default


def _join_tags(value: Any) -> str:
    return ", ".join(str(item) for item in value) if isinstance(value, list) else ""


def _draft_from_initial(initial: dict[str, Any]) -> dict[str, Any]:
    return {
        "age": int(initial.get("age", 30)),
        "gender": initial.get("gender", "other"),
        "height_cm": float(initial.get("height_cm", 170.0)),
        "weight_kg": float(initial.get("weight_kg", 70.0)),
        "activity_level": initial.get("activity_level", "moderate"),
        "goal": initial.get("goal", "maintain"),
        "meals_per_day": int(initial.get("meals_per_day", 3)),
        "cooking_time": initial.get("cooking_time", "quick"),
        "budget_level": initial.get("budget_level", "medium"),
        "disliked_foods_raw": _join_tags(initial.get("disliked_foods")),
        "dietary_restrictions_raw": _join_tags(initial.get("dietary_restrictions")),
        "allergies_raw": _join_tags(initial.get("allergies")),
        "plan_days": int(initial.get("plan_days", 7)),
    }


def _payload_from_draft(draft: dict[str, Any]) -> dict[str, Any]:
    return {
        "age": int(draft["age"]),
        "gender": draft["gender"],
        "weight_kg": float(draft["weight_kg"]),
        "height_cm": float(draft["height_cm"]),
        "activity_level": draft["activity_level"],
        "goal": draft["goal"],
        "meals_per_day": int(draft["meals_per_day"]),
        "cooking_time": draft["cooking_time"],
        "budget_level": draft["budget_level"],
        "disliked_foods": _split_tags(draft.get("disliked_foods_raw", "")),
        "dietary_restrictions": _split_tags(draft.get("dietary_restrictions_raw", "")),
        "allergies": _split_tags(draft.get("allergies_raw", "")),
        "plan_days": int(draft["plan_days"]),
    }


def _render_progress(step: int, total: int) -> None:
    dots = "".join(
        f'<span class="nutrios-profile-dot{" nutrios-profile-dot--active" if idx <= step else ""}"></span>'
        for idx in range(total)
    )
    st.markdown(
        f'<div class="nutrios-profile-dots" aria-label="Step {step + 1} of {total}">{dots}</div>',
        unsafe_allow_html=True,
    )


def _render_profile_form_css() -> None:
    st.markdown(
        """
        <style>
        /* Extremely high specificity to override cached onboarding.css rules */
        html body .stApp[class] div[data-testid="stVerticalBlockBorderWrapper"][data-testid] {
            width: 100% !important;   
            max-width: 900px !important;
            margin: 48px auto 0 !important;
            padding: 64px 56px !important;
            min-height: 460px !important;

            background:
                radial-gradient(circle at 88% 0%, rgba(111, 230, 201, 0.16), transparent 32%),
                linear-gradient(155deg, rgba(255, 255, 255, 1), rgba(245, 247, 255, 0.9)) !important;

            border: 1px solid rgba(68, 77, 136, 0.1) !important;
            border-radius: 32px !important;

            box-shadow:
                0 40px 100px rgba(44, 54, 111, 0.22),
                0 14px 38px rgba(44, 54, 111, 0.12),
                inset 0 2px 4px rgba(255, 255, 255, 0.9) !important;

            backdrop-filter: blur(20px) saturate(1.2) !important;
            position: relative !important;
            overflow: visible !important;
            transform: translateY(-8px) !important;
            z-index: 10 !important;
        }

        html body .stApp[class] div[data-testid="stVerticalBlockBorderWrapper"][data-testid] > div {
            border: 0 !important;
            outline: 0 !important;
        }

        html body .stApp[class] div[data-testid="stVerticalBlockBorderWrapper"][data-testid] label,
        html body .stApp[class] div[data-testid="stVerticalBlockBorderWrapper"][data-testid] label p,
        html body .stApp[class] div[data-testid="stVerticalBlockBorderWrapper"][data-testid] label span {
            color: #2c366f !important;
            font-size: 0.8rem !important;
            font-weight: 800 !important;
            letter-spacing: 0.1em !important;
            text-transform: uppercase !important;
        }

        html body .stApp[class] div[data-testid="stVerticalBlockBorderWrapper"][data-testid] div[data-baseweb="input"],
        html body .stApp[class] div[data-testid="stVerticalBlockBorderWrapper"][data-testid] div[data-baseweb="select"] > div,
        html body .stApp[class] div[data-testid="stVerticalBlockBorderWrapper"][data-testid] textarea {
            background: #f4f6fa !important;
            border: 1px solid rgba(68, 77, 136, 0.15) !important;
            border-radius: 14px !important;
            box-shadow: inset 0 2px 5px rgba(44, 54, 111, 0.04) !important;
        }

        html body .stApp[class] div[data-testid="stVerticalBlockBorderWrapper"][data-testid] .stButton > button {
            min-height: 3.2rem !important;
            padding: 0.5rem 1rem !important;
            border-radius: 999px !important;
            font-weight: 800 !important;
            font-size: 1.05rem !important;
            letter-spacing: 0.02em !important;
            margin-top: 1.5rem !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_profile_form(initial: dict[str, Any] | None = None) -> dict[str, Any] | None:
    initial = initial if isinstance(initial, dict) else {}
    if PROFILE_DRAFT_KEY not in st.session_state:
        st.session_state[PROFILE_DRAFT_KEY] = _draft_from_initial(initial)
    if PROFILE_STEP_KEY not in st.session_state:
        st.session_state[PROFILE_STEP_KEY] = 0

    draft = st.session_state[PROFILE_DRAFT_KEY]
    step = max(0, min(int(st.session_state[PROFILE_STEP_KEY]), 4))
    st.session_state[PROFILE_STEP_KEY] = step

    st.markdown('<div data-nutrios-profile-onboarding></div>', unsafe_allow_html=True)

    # Increase the center column ratio to make the card wider horizontally
    _, center, _ = st.columns([1, 2.8, 1])
    with center:
        with st.container(border=True):
            _render_profile_form_css()
            st.markdown('<p class="nutrios-profile-kicker">NutriOS profile</p>', unsafe_allow_html=True)

            if step == 0:
                st.markdown('<h2 class="nutrios-profile-title">Let’s start with your basics.</h2><p class="nutrios-profile-subtitle">Tell us a bit about yourself to help our AI agents calibrate your baseline.</p>', unsafe_allow_html=True)
                c1, c2 = st.columns(2)
                with c1:
                    draft["age"] = st.number_input("AGE", min_value=18, max_value=120, value=int(draft["age"]), step=1, key="nutrios_profile_age")
                with c2:
                    gender_options = ["male", "female", "other"]
                    draft["gender"] = st.selectbox("GENDER", options=gender_options, index=_index(gender_options, draft.get("gender"), 2), key="nutrios_profile_gender")
            elif step == 1:
                st.markdown('<h2 class="nutrios-profile-title">Build your body profile.</h2><p class="nutrios-profile-subtitle">These baseline measurements keep recommendations grounded in your current profile.</p>', unsafe_allow_html=True)
                c1, c2 = st.columns(2)
                with c1:
                    draft["height_cm"] = st.number_input("HEIGHT (CM)", min_value=80.0, max_value=250.0, value=float(draft["height_cm"]), step=0.5, key="nutrios_profile_height_cm")
                with c2:
                    draft["weight_kg"] = st.number_input("WEIGHT (KG)", min_value=30.0, max_value=400.0, value=float(draft["weight_kg"]), step=0.1, key="nutrios_profile_weight_kg")
            elif step == 2:
                st.markdown('<h2 class="nutrios-profile-title">Tune your goal and activity.</h2><p class="nutrios-profile-subtitle">NutriOS uses this to calibrate the direction and intensity of your plan.</p>', unsafe_allow_html=True)
                c1, c2 = st.columns(2)
                with c1:
                    goal_options = ["lose", "gain", "maintain"]
                    draft["goal"] = st.selectbox("GOAL", options=goal_options, index=_index(goal_options, draft.get("goal"), 2), key="nutrios_profile_goal")
                with c2:
                    activity_options = ["sedentary", "light", "moderate", "active", "very_active"]
                    draft["activity_level"] = st.selectbox("ACTIVITY LEVEL", options=activity_options, index=_index(activity_options, draft.get("activity_level"), 2), key="nutrios_profile_activity_level")
            elif step == 3:
                st.markdown('<h2 class="nutrios-profile-title">Shape your daily rhythm.</h2><p class="nutrios-profile-subtitle">Set practical planning preferences so the final plan fits your time, budget, and schedule.</p>', unsafe_allow_html=True)
                c1, c2 = st.columns(2)
                with c1:
                    draft["meals_per_day"] = st.number_input("MEALS PER DAY", min_value=1, max_value=8, value=int(draft["meals_per_day"]), step=1, key="nutrios_profile_meals_per_day")
                    budget_options = ["low", "medium", "high"]
                    draft["budget_level"] = st.selectbox("BUDGET LEVEL", options=budget_options, index=_index(budget_options, draft.get("budget_level"), 1), key="nutrios_profile_budget_level")
                with c2:
                    cooking_options = ["quick", "moderate", "relaxed"]
                    draft["cooking_time"] = st.selectbox("COOKING TIME", options=cooking_options, index=_index(cooking_options, draft.get("cooking_time"), 0), key="nutrios_profile_cooking_time")
                    draft["plan_days"] = st.number_input("PLAN DAYS", min_value=1, max_value=14, value=int(draft["plan_days"]), step=1, key="nutrios_profile_plan_days")
            elif step == 4:
                st.markdown('<h2 class="nutrios-profile-title">Add restrictions and preferences.</h2><p class="nutrios-profile-subtitle">List anything NutriOS should avoid or respect when preparing your personalized plan.</p>', unsafe_allow_html=True)
                draft["disliked_foods_raw"] = st.text_area("DISLIKED FOODS", value=str(draft.get("disliked_foods_raw", "")), placeholder="olives, blue cheese", height=90, key="nutrios_profile_disliked_foods")
                c1, c2 = st.columns(2)
                with c1:
                    draft["dietary_restrictions_raw"] = st.text_area("DIETARY RESTRICTIONS", value=str(draft.get("dietary_restrictions_raw", "")), placeholder="vegetarian, halal-friendly", height=90, key="nutrios_profile_dietary_restrictions")
                with c2:
                    draft["allergies_raw"] = st.text_area("ALLERGIES", value=str(draft.get("allergies_raw", "")), placeholder="peanuts, shellfish", height=90, key="nutrios_profile_allergies")

            _render_progress(step, 5)

            c1, c2 = st.columns([1, 1])
            with c1:
                if st.button("Previous", type="secondary", disabled=step == 0, use_container_width=True):
                    st.session_state[PROFILE_STEP_KEY] = step - 1
                    st.rerun()
            with c2:
                if step < 4:
                    if st.button("Next", type="primary", use_container_width=True):
                        st.session_state[PROFILE_STEP_KEY] = step + 1
                        st.rerun()
                elif st.button("Continue to Profile Brief", type="primary", use_container_width=True):
                    return _payload_from_draft(draft)

    return None
