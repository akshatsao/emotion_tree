from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

import streamlit as st

from ai.narrator import narrate_story_to_mp3
from ai.story_generator import (
    GeminiStoryError,
    build_fallback_story,
    generate_tree_story,
)
from core.emotion_inference import infer_tree_emotion
from core.factors import TreePhysiology, build_tree_physiology
from core.human_mapping import map_tree_to_human_emotion
from utils.randomizer import generate_random_scenario
from utils.validators import validate_age, validate_manual_inputs, validate_name


OUTPUT_AUDIO_DIR = Path("outputs") / "audio"
SESSION_RESULT_KEY = "tree_narrative_result"
USER_EMOTION_OPTIONS = [
    "None (let system infer)",
    "calm",
    "anxious",
    "burnt out",
    "hopeful",
    "overwhelmed",
    "reflective",
    "grieving",
    "content",
]
USER_EMOTION_INFO = {
    "calm": ("calm", "Steady breath, gentle balance, room to simply be."),
    "anxious": ("anxiety", "Tightness, restlessness, and a mind reaching for control."),
    "burnout": ("burnout", "Overheated effort with thinning reserves and frayed attention."),
    "burnt out": ("burnout", "Overheated effort with thinning reserves and frayed attention."),
    "hopeful": ("hopeful", "Open to renewal and care, leaning toward gentle change."),
    "overwhelmed": ("overwhelmed", "Too many demands at once, flooding the senses."),
    "reflective": ("reflective", "A quiet inward gaze, sorting experiences into meaning."),
    "grieving": ("grieving", "Carrying loss tenderly while staying present to what remains."),
    "content": ("contentment", "Warm ease in body and mind, enoughness without striving."),
}


def build_manual_physiology(
    sap_flow: float,
    vpd: float,
    canopy_temperature_delta: float,
    soil_moisture: float,
    growth_rate: float,
) -> TreePhysiology:
    chlorophyll = 0.6
    light_exposure = vpd
    soil_ec = 0.4
    return build_tree_physiology(
        sap_flow=sap_flow,
        growth_rate=growth_rate,
        canopy_temperature_delta=canopy_temperature_delta,
        chlorophyll_activity=chlorophyll,
        vpd=vpd,
        soil_moisture_tension=soil_moisture,
        light_exposure=light_exposure,
        soil_ec=soil_ec,
    )


def render_header() -> None:
    st.title("Human–Tree Emotional Narrative AI")
    st.subheader("A tree speaks its lived experience to mirror your inner weather.")


def render_sidebar() -> str:
    st.sidebar.header("Mode")
    mode = st.sidebar.radio(
        "Choose interaction mode",
        options=["Manual input", "Random scenario"],
        index=0,
    )
    return mode


def render_user_info() -> tuple[str, int]:
    st.header("1. About You")
    name_input = st.text_input("Your name")
    age_input = st.number_input("Your age", min_value=1, max_value=120, value=28, step=1)
    return name_input, int(age_input)


def render_user_emotion_selector() -> Optional[str]:
    st.caption("Optionally share how you feel right now.")
    choice = st.selectbox("Your current emotion (optional)", USER_EMOTION_OPTIONS, index=0)
    if choice == USER_EMOTION_OPTIONS[0]:
        return None
    return choice.lower()


def render_manual_controls() -> tuple[float, float, float, float, float]:
    st.header("2. Tree State (Manual)")
    st.caption("Adjust the sliders to describe how the tree feels in its body.")

    sap_flow = st.slider(
        "Sap flow (0 = barely moving, 1 = strong flow)",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.05,
    )
    vpd = st.slider(
        "Air dryness (VPD) (0 = moist, 1 = very dry)",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.05,
    )
    canopy_temp = st.slider(
        "Canopy warmth (0 = cool, 1 = very warm)",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.05,
    )
    soil_moisture = st.slider(
        "Soil tension (0 = soft and generous, 1 = dry and tight)",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.05,
    )
    growth_rate = st.slider(
        "Growth pulse (0 = still, 1 = stretching fast)",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.05,
    )

    return sap_flow, vpd, canopy_temp, soil_moisture, growth_rate


def render_random_controls() -> None:
    st.header("2. Tree State (Random)")
    st.caption("Let the system imagine a plausible moment in the tree's life.")


def run_narrative_pipeline(
    user_name: str,
    user_age: int,
    physiology: TreePhysiology,
    user_emotion_label: Optional[str],
) -> Dict[str, Any]:
    inference = infer_tree_emotion(physiology)
    human_mapping = map_tree_to_human_emotion(inference.emotion)

    if user_emotion_label:
        if user_emotion_label in USER_EMOTION_INFO:
            canonical, desc = USER_EMOTION_INFO[user_emotion_label]
        else:
            canonical, desc = user_emotion_label, user_emotion_label
        from core.human_mapping import HumanEmotionMapping
        human_mapping = HumanEmotionMapping(label=canonical, description=desc)
        human_source = "selected"
    else:
        human_source = "inferred"

    try:
        story = generate_tree_story(
            user_name=user_name,
            user_age=user_age,
            tree_emotion=inference.emotion,
            human_mapping=human_mapping,
            physiology=physiology,
            inference=inference,
        )
        used_fallback = False
        gemini_error_kind: Optional[str] = None
        gemini_error_message: Optional[str] = None
    except GeminiStoryError as err:
        story = build_fallback_story(
            user_name=user_name,
            user_age=user_age,
            tree_emotion=inference.emotion,
            human_mapping=human_mapping,
            physiology=physiology,
            inference=inference,
        )
        used_fallback = True
        gemini_error_kind = err.kind
        gemini_error_message = str(err)

    audio_path: Optional[Path] = None
    try:
        audio_path = narrate_story_to_mp3(
            text=story,
            output_dir=OUTPUT_AUDIO_DIR,
        )
    except Exception:
        audio_path = None

    return {
        "tree_emotion": inference.emotion.value,
        "tree_explanation": inference.explanation,
        "human_label": human_mapping.label,
        "human_description": human_mapping.description,
        "human_source": human_source,
        "story": story,
        "audio_path": audio_path,
        "used_fallback": used_fallback,
        "gemini_error_kind": gemini_error_kind,
        "gemini_error_message": gemini_error_message,
    }


def render_output_panel(result: Dict[str, Any]) -> None:
    st.header("3. Tree Reflection")

    cols = st.columns(2)
    with cols[0]:
        st.markdown(f"**Tree Emotion (Inferred) 🌳:** {result['tree_emotion']}")
        source = result.get("human_source") or "inferred"
        label_text = "Human Emotion (Selected) 🧠:" if source == "selected" else "Human Emotion (Inferred) 🧠:"
        st.markdown(f"**{label_text}** {result['human_label']}")
    with cols[1]:
        st.caption(result["human_description"])

    if result.get("used_fallback"):
        st.info(
            "Gemini was temporarily unavailable. This story is generated from a built-in narrative template."
        )

    st.markdown("**Narrative 📜**")
    st.write(result["story"])

    audio_path = result.get("audio_path")
    st.markdown("**Voice narration 🔊**")
    if audio_path is not None:
        st.audio(str(audio_path), format="audio/mp3")
    else:
        st.caption("Audio narration is currently unavailable, but the full text is shown above.")


def main() -> None:
    st.set_page_config(
        page_title="Human–Tree Emotional Narrative AI",
        page_icon="🌳",
        layout="centered",
    )

    render_header()
    mode = render_sidebar()

    name_input, age_input = render_user_info()
    user_emotion_input = render_user_emotion_selector()

    physiology: Optional[TreePhysiology] = None

    if mode == "Manual input":
        sap_flow, vpd, canopy_temp, soil_moisture, growth_rate = render_manual_controls()
        generate_button_label = "Generate tree narrative"
    else:
        render_random_controls()
        generate_button_label = "Generate random tree narrative"

    if st.button(generate_button_label, type="primary"):
        try:
            name = validate_name(name_input)
            age = validate_age(age_input)

            if mode == "Manual input":
                (
                    sap_flow_v,
                    vpd_v,
                    canopy_v,
                    soil_m_v,
                    growth_v,
                ) = validate_manual_inputs(
                    sap_flow=sap_flow,
                    vpd=vpd,
                    canopy_temperature_delta=canopy_temp,
                    soil_moisture=soil_moisture,
                    growth_rate=growth_rate,
                )
                physiology = build_manual_physiology(
                    sap_flow=sap_flow_v,
                    vpd=vpd_v,
                    canopy_temperature_delta=canopy_v,
                    soil_moisture=soil_m_v,
                    growth_rate=growth_v,
                )
            else:
                random_scenario = generate_random_scenario()
                physiology = random_scenario.physiology

            with st.spinner("Listening to the tree and shaping its story..."):
                result = run_narrative_pipeline(
                    user_name=name,
                    user_age=age,
                    physiology=physiology,
                    user_emotion_label=user_emotion_input,
                )

            st.session_state[SESSION_RESULT_KEY] = result
        except Exception as exc:
            st.error(str(exc))

    result_state = st.session_state.get(SESSION_RESULT_KEY)
    if result_state is not None:
        render_output_panel(result_state)


if __name__ == "__main__":
    main()

