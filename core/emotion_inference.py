from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .factors import TreePhysiology


class TreeEmotion(str, Enum):
    PANIC = "panic"
    HEAT_STRESS = "heat_stress"
    SICKNESS = "sickness"
    THRIVING = "thriving"
    CALM = "calm"


@dataclass(frozen=True)
class EmotionInferenceResult:
    emotion: TreeEmotion
    explanation: str


def infer_tree_emotion(physiology: TreePhysiology) -> EmotionInferenceResult:
    internal = physiology.internal
    external = physiology.external

    vpd = external.vpd
    sap_flow = internal.sap_flow
    canopy_temp = internal.canopy_temperature_delta
    light = external.light_exposure
    soil_moisture = external.soil_moisture_tension
    soil_ec = external.soil_ec
    growth = internal.growth_rate
    chlorophyll = internal.chlorophyll_activity

    if vpd >= 0.8 and sap_flow <= 0.3:
        explanation = (
            "High atmospheric dryness with weak sap movement suggests acute water stress."
        )
        return EmotionInferenceResult(emotion=TreeEmotion.PANIC, explanation=explanation)

    if canopy_temp >= 0.75 and light >= 0.7 and vpd >= 0.6:
        explanation = (
            "Canopy warmth, intense light, and dry air indicate heat overload in the crown."
        )
        return EmotionInferenceResult(
            emotion=TreeEmotion.HEAT_STRESS, explanation=explanation
        )

    if (soil_moisture >= 0.75 and sap_flow <= 0.3) or (
        soil_ec >= 0.7 and chlorophyll <= 0.4
    ):
        explanation = (
            "Roots are surrounded by heavy or saline soil while transport and vitality remain low."
        )
        return EmotionInferenceResult(
            emotion=TreeEmotion.SICKNESS, explanation=explanation
        )

    if (
        growth >= 0.6
        and 0.3 <= soil_moisture <= 0.7
        and 0.3 <= vpd <= 0.7
        and 0.3 <= light <= 0.7
    ):
        explanation = (
            "Steady growth with moderate light, moisture, and air dryness suggests flourishing balance."
        )
        return EmotionInferenceResult(
            emotion=TreeEmotion.THRIVING, explanation=explanation
        )

    explanation = (
        "Conditions stay within gentle ranges without strong stress signals or rapid growth."
    )
    return EmotionInferenceResult(emotion=TreeEmotion.CALM, explanation=explanation)


def summarize_physiology_for_prompt(physiology: TreePhysiology) -> str:
    internal = physiology.internal
    external = physiology.external

    descriptors = []

    if internal.sap_flow <= 0.25:
        descriptors.append("dry veins and slow-moving sap")
    elif internal.sap_flow >= 0.75:
        descriptors.append("strong sap streams rising through the trunk")
    else:
        descriptors.append("steady sap pulsing quietly inside")

    if external.vpd >= 0.75:
        descriptors.append("air that pulls moisture away quickly")
    elif external.vpd <= 0.25:
        descriptors.append("soft, moist air resting on the canopy")

    if internal.canopy_temperature_delta >= 0.7:
        descriptors.append("a heated crown soaking in intense warmth")
    elif internal.canopy_temperature_delta <= 0.3:
        descriptors.append("a cool canopy touched by gentle air")

    if internal.growth_rate >= 0.6:
        descriptors.append("new rings and quiet stretching toward the sky")
    elif internal.growth_rate <= 0.2:
        descriptors.append("barely growing, holding still and saving energy")

    if external.soil_moisture_tension >= 0.75:
        descriptors.append("roots gripping dense, thirsty soil")
    elif external.soil_moisture_tension <= 0.25:
        descriptors.append("roots resting in soft, generous soil")

    if external.light_exposure >= 0.7:
        descriptors.append("bright light pressing on every leaf")
    elif external.light_exposure <= 0.3:
        descriptors.append("dim, filtered light weaving through the branches")

    if external.soil_ec >= 0.7:
        descriptors.append("soil that tastes heavy and sharp at the roots")

    if internal.chlorophyll_activity >= 0.7:
        descriptors.append("leaves eager to drink in light")
    elif internal.chlorophyll_activity <= 0.3:
        descriptors.append("tired leaves slow to catch the morning")

    return ", ".join(descriptors)
