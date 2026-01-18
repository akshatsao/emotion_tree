from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from .emotion_inference import TreeEmotion


@dataclass(frozen=True)
class HumanEmotionMapping:
    label: str
    description: str


TREE_TO_HUMAN_EMOTION: Dict[TreeEmotion, HumanEmotionMapping] = {
    TreeEmotion.PANIC: HumanEmotionMapping(
        label="anxiety",
        description="A sense of urgency, tightness, and worry about running out of what is needed.",
    ),
    TreeEmotion.HEAT_STRESS: HumanEmotionMapping(
        label="burnout",
        description="Overextended and overheated, carrying more than feels sustainable.",
    ),
    TreeEmotion.SICKNESS: HumanEmotionMapping(
        label="exhaustion",
        description="Low energy, heaviness in the body, and difficulty moving forward.",
    ),
    TreeEmotion.THRIVING: HumanEmotionMapping(
        label="contentment",
        description="Grounded happiness, steady growth, and quiet confidence.",
    ),
    TreeEmotion.CALM: HumanEmotionMapping(
        label="balance",
        description="A peaceful middle place with room to breathe and simply be.",
    ),
}


def map_tree_to_human_emotion(tree_emotion: TreeEmotion) -> HumanEmotionMapping:
    return TREE_TO_HUMAN_EMOTION[tree_emotion]

