from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Tuple

from core.emotion_inference import EmotionInferenceResult, TreeEmotion, infer_tree_emotion
from core.factors import TreePhysiology, build_tree_physiology, clamp_factor


@dataclass(frozen=True)
class RandomScenario:
    physiology: TreePhysiology
    tree_emotion: TreeEmotion
    inference: EmotionInferenceResult


def _sample_range(low: float, high: float) -> float:
    return clamp_factor(random.uniform(low, high))


def generate_random_physiology_for_emotion(tree_emotion: TreeEmotion) -> TreePhysiology:
    if tree_emotion == TreeEmotion.PANIC:
        sap_flow = _sample_range(0.0, 0.3)
        vpd = _sample_range(0.8, 1.0)
        canopy = _sample_range(0.4, 0.8)
        light = _sample_range(0.5, 1.0)
        soil_moisture = _sample_range(0.4, 0.9)
        growth = _sample_range(0.1, 0.4)
    elif tree_emotion == TreeEmotion.HEAT_STRESS:
        sap_flow = _sample_range(0.3, 0.7)
        vpd = _sample_range(0.6, 1.0)
        canopy = _sample_range(0.75, 1.0)
        light = _sample_range(0.7, 1.0)
        soil_moisture = _sample_range(0.3, 0.6)
        growth = _sample_range(0.2, 0.5)
    elif tree_emotion == TreeEmotion.SICKNESS:
        sap_flow = _sample_range(0.0, 0.3)
        vpd = _sample_range(0.2, 0.7)
        canopy = _sample_range(0.2, 0.6)
        light = _sample_range(0.2, 0.6)
        soil_moisture = _sample_range(0.7, 1.0)
        growth = _sample_range(0.0, 0.3)
    elif tree_emotion == TreeEmotion.THRIVING:
        sap_flow = _sample_range(0.6, 1.0)
        vpd = _sample_range(0.3, 0.7)
        canopy = _sample_range(0.3, 0.6)
        light = _sample_range(0.4, 0.7)
        soil_moisture = _sample_range(0.3, 0.7)
        growth = _sample_range(0.6, 1.0)
    else:
        sap_flow = _sample_range(0.3, 0.7)
        vpd = _sample_range(0.3, 0.6)
        canopy = _sample_range(0.2, 0.5)
        light = _sample_range(0.2, 0.6)
        soil_moisture = _sample_range(0.3, 0.7)
        growth = _sample_range(0.3, 0.6)

    chlorophyll = _sample_range(0.3, 0.9)
    soil_ec = _sample_range(0.2, 0.8)

    return build_tree_physiology(
        sap_flow=sap_flow,
        growth_rate=growth,
        canopy_temperature_delta=canopy,
        chlorophyll_activity=chlorophyll,
        vpd=vpd,
        soil_moisture_tension=soil_moisture,
        light_exposure=light,
        soil_ec=soil_ec,
    )


def generate_random_scenario() -> RandomScenario:
    target_emotion = random.choice(
        [
            TreeEmotion.PANIC,
            TreeEmotion.HEAT_STRESS,
            TreeEmotion.SICKNESS,
            TreeEmotion.THRIVING,
            TreeEmotion.CALM,
        ]
    )
    physiology = generate_random_physiology_for_emotion(target_emotion)
    inference = infer_tree_emotion(physiology)
    return RandomScenario(
        physiology=physiology,
        tree_emotion=inference.emotion,
        inference=inference,
    )

