from __future__ import annotations

import os
from typing import Optional
import random

from google import genai
from google.genai import types as genai_types
from google.genai.types import HttpOptions

from core.emotion_inference import (
    EmotionInferenceResult,
    TreeEmotion,
    summarize_physiology_for_prompt,
)
from core.factors import TreePhysiology
from core.human_mapping import HumanEmotionMapping


GEMINI_MODEL_NAME = "gemini-1.5-flash-001"

GENERATION_CONFIG = genai_types.GenerateContentConfig(
    max_output_tokens=1200,
    temperature=0.8,
    top_p=0.95,
)


class GeminiStoryError(Exception):
    def __init__(self, kind: str, message: str):
        self.kind = kind
        super().__init__(message)


def _build_client() -> genai.Client:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GOOGLE_API_KEY is not set. Configure it in your environment to use Gemini."
        )
    return genai.Client(
        api_key=api_key,
        http_options=HttpOptions(api_version="v1"),
    )


def build_story_prompt(
    user_name: str,
    user_age: int,
    tree_emotion: TreeEmotion,
    human_mapping: HumanEmotionMapping,
    physiology: TreePhysiology,
    inference: EmotionInferenceResult,
) -> str:
    physiology_description = summarize_physiology_for_prompt(physiology)

    return (
        "You are an old tree speaking directly to a human who is listening under your branches.\n"
        "Write a reflective, emotionally intelligent narrative in the first person as the tree.\n"
        "Address the listener in the second person throughout.\n"
        "Personalize the narration for the listener named "
        f"{user_name} who is {user_age} years old.\n"
        "Write approximately 500 words (acceptable range 450–550 words).\n"
        "Do not mention sensors, numbers, machines, data, or technology.\n"
        "Do not mention artificial intelligence, models, or being a program.\n"
        "Instead, express experience through sensations of thirst, heat, stillness, growth, and the passing of time.\n"
        "Use interpretive phrasing that connects bodily cues to emotions, including lines like:\n"
        "“This indicates that…”, “In my body, this means…”, “To me, this feels like…”, “I am feeling…”, “I feel…”, “Inside me, this feels like…”.\n"
        "Use sustainability metaphors about care, limits, regeneration, and interdependence.\n"
        "Target a length that would take about four to five minutes to read aloud at a calm pace.\n"
        "Current inner condition of the tree is summarized as:\n"
        f"- Emotional state: {tree_emotion.value}\n"
        f"- Human mirror emotion: {human_mapping.label} ({human_mapping.description})\n"
        f"- Bodily experience: {physiology_description}\n"
        f"- Interpreted feeling: {inference.explanation}\n"
        "Weave these elements into the story without naming them explicitly.\n"
        "Write in rich, sensory language but stay grounded and clear, not overly ornate.\n"
        "End with a gentle invitation for the listener to care for both themselves and the living world."
    )


def build_fallback_story(
    user_name: str,
    user_age: int,
    tree_emotion: TreeEmotion,
    human_mapping: HumanEmotionMapping,
    physiology: TreePhysiology,
    inference: EmotionInferenceResult,
) -> str:
    physiology_description = summarize_physiology_for_prompt(physiology)

    modes = [
        "quiet_reflection",
        "gentle_guidance",
        "shared_struggle",
        "observational_wisdom",
        "seasonal_metaphor",
        "growth_after_rest",
    ]

    def select_mode() -> str:
        if tree_emotion == TreeEmotion.PANIC:
            return random.choice(["gentle_guidance", "shared_struggle", "seasonal_metaphor"])
        if tree_emotion == TreeEmotion.HEAT_STRESS:
            return random.choice(["gentle_guidance", "observational_wisdom", "seasonal_metaphor"])
        if tree_emotion == TreeEmotion.SICKNESS:
            return random.choice(["quiet_reflection", "growth_after_rest", "shared_struggle"])
        if tree_emotion == TreeEmotion.THRIVING:
            return random.choice(["observational_wisdom", "quiet_reflection", "growth_after_rest"])
        return random.choice(modes)

    mode = select_mode()

    openers = {
        "quiet_reflection": [
            f"I have watched you arrive, {user_name}, and the grove grows quieter.",
            f"You come to me, {user_name}, and the air becomes a gentle room.",
        ],
        "gentle_guidance": [
            f"Sit close to my trunk, {user_name}. Let the ground take some of your weight.",
            f"Lean here, {user_name}. Let the earth carry what your shoulders cannot.",
        ],
        "shared_struggle": [
            f"We are both learning how to move through hard weather, {user_name}.",
            f"I know this season’s roughness, {user_name}, and I hear something like it in you.",
        ],
        "observational_wisdom": [
            f"My rings carry long memory, {user_name}. I have seen patterns return and soften.",
            f"Years have taught me patience, {user_name}. I have learned to turn small care into change.",
        ],
        "seasonal_metaphor": [
            f"The season turns in me, {user_name}, and I feel its edge against my bark.",
            f"In my body the season leans, {user_name}, toward a careful shift of light.",
        ],
        "growth_after_rest": [
            f"I have been still, {user_name}, and now a slow pulse rises in my sap.",
            f"Rest has held me, {user_name}, and from that stillness growth begins again.",
        ],
    }[mode]

    framings = [
        f"Inside me, this feels like {physiology_description}.",
        f"In my body, this means {physiology_description}.",
        f"To me, this feels like {physiology_description}.",
    ]

    mirrors = [
        f"In you I sense {human_mapping.label}, and I am feeling its echo.",
        f"Your presence carries {human_mapping.label}, and I feel it settle near my roots.",
        f"You are near me with {human_mapping.label}, and I am feeling its weight and movement.",
    ]

    mirror_desc = [
        f"It moves like {human_mapping.description.lower()}.",
        f"It has the texture of {human_mapping.description.lower()}.",
        f"It breathes as {human_mapping.description.lower()}.",
    ]

    interpretives = [
        f"This indicates that I am feeling the season press on me in a particular way.",
        f"This indicates that I feel a need to slow, breathe, and choose gentler rhythms.",
        f"This indicates that I am carrying more than I can release without care.",
        f"In my body, this means my sap moves more carefully and I am feeling alert.",
        f"In my body, this means I am feeling stretched and seeking shade.",
        f"To me, this feels like leaning toward water and away from harsh light.",
        f"I am feeling a small ache that asks for patience and time.",
        f"I feel a quiet urge to rest and then to reach again.",
    ]

    guidance_blocks = {
        "gentle_guidance": [
            "Let your breath slow until it matches the small winds in my leaves.",
            "Set down one worry at a time; the earth is patient enough to hold them.",
        ],
        "shared_struggle": [
            "When dryness rises, I reach deeper. You can do this in your own way.",
            "Even in heavy heat, small shade helps. Find your patches of shade.",
        ],
        "quiet_reflection": [
            "Notice how stillness gives shape to feeling instead of hiding it.",
            "Let quiet name what is present without asking it to be different yet.",
        ],
        "observational_wisdom": [
            "Patterns repeat until care interrupts them. Choose a smaller rhythm today.",
            "The smallest kindness is a seed. Plant it where you stand.",
        ],
        "seasonal_metaphor": [
            "When the day is harsh, shelter for a time as a leaf closes.",
            "When gentle weather returns, open slowly and without apology.",
        ],
        "growth_after_rest": [
            "Rest is not failure; it is soil. Growth rises from that bed.",
            "Begin again with a short reach toward light and a long breath.",
        ],
    }[mode]

    closers = {
        "gentle_guidance": [
            "Carry a promise to care for your body as you would a sapling.",
            "Leave with one simple intention: be softer with your limits.",
        ],
        "shared_struggle": [
            "We will cross this weather together, slowly and with care.",
            "Let us meet the next day with patience and steady roots.",
        ],
        "quiet_reflection": [
            "Stay until you feel a small ease. Then take it with you.",
            "Hold a shard of quiet in your pocket for the busy hours.",
        ],
        "observational_wisdom": [
            "Choose a kinder rhythm; let it repeat until it becomes you.",
            "Trust small changes. The forest was built this way.",
        ],
        "seasonal_metaphor": [
            "Seasons turn with us. Let your day turn gently too.",
            "When this weather passes, open again toward the light.",
        ],
        "growth_after_rest": [
            "Begin where you are. Growth will join you when it is time.",
            "Keep a slow pace. It is enough for roots and for hearts.",
        ],
    }[mode]

    opening = random.choice(openers)
    framing = random.choice(framings)
    mirror = random.choice(mirrors)
    mirror_d = random.choice(mirror_desc)

    sensorial = [
        "I know thirst and the relief of rain.",
        "I know heat and the mercy of shade.",
        "I know stillness and the return of growth.",
    ]
    if tree_emotion == TreeEmotion.PANIC:
        sensorial.extend(["I know sharp air and a pull toward depth.", "I know longing for water."])
    elif tree_emotion == TreeEmotion.HEAT_STRESS:
        sensorial.extend(["I know heavy light on my leaves.", "I know the ache of warm nights."])
    elif tree_emotion == TreeEmotion.SICKNESS:
        sensorial.extend(["I know weight and careful breathing.", "I know slow days that mend."])
    elif tree_emotion == TreeEmotion.THRIVING:
        sensorial.extend(["I know an easy stretch toward light.", "I know roots that hum with balance."])
    else:
        sensorial.extend(["I know quiet, and I know enoughness."])

    extra = []
    if random.random() < 0.6:
        extra.append(random.choice(sensorial))
    if random.random() < 0.4:
        extra.append(random.choice(sensorial))
    if random.random() < 0.7:
        extra.append(random.choice(interpretives))
    if random.random() < 0.5:
        extra.append(random.choice(interpretives))

    body = [
        f"{inference.explanation}",
        framing,
        mirror,
        mirror_d,
        random.choice(interpretives),
    ] + guidance_blocks + extra

    paragraphs = []
    p1 = [opening, random.choice(framings), random.choice(interpretives)]
    p2 = [f"{inference.explanation}", mirror, mirror_d, random.choice(interpretives)]
    p3 = guidance_blocks + [random.choice(framings)]
    p4 = extra + [random.choice(interpretives)]
    p5 = [random.choice(closers)]

    def join_block(block: list[str]) -> str:
        return " ".join(block)

    paragraphs.append(join_block(p1))
    paragraphs.append(join_block(p2))
    paragraphs.append(join_block(p3))
    paragraphs.append(join_block(p4))
    paragraphs.append(join_block(p5))

    text = "\n\n".join(paragraphs).strip()

    def wc(s: str) -> int:
        return len(s.split())

    min_w = 450
    max_w = 550

    if wc(text) < min_w:
        fillers = []
        fillers.extend(random.sample(interpretives, k=min(3, len(interpretives))))
        fillers.extend(random.sample(sensorial, k=min(3, len(sensorial))))
        fillers.extend(guidance_blocks[:2])
        paragraphs.insert(3, join_block(fillers))
        text = "\n\n".join(paragraphs).strip()

    if wc(text) > max_w:
        if len(paragraphs) > 4:
            paragraphs.pop(3)
        text = "\n\n".join(paragraphs).strip()

    while wc(text) < min_w:
        paragraphs.append(join_block([random.choice(interpretives), random.choice(sensorial)]))
        text = "\n\n".join(paragraphs).strip()

    while wc(text) > max_w and len(paragraphs) > 3:
        paragraphs.pop(-2)
        text = "\n\n".join(paragraphs).strip()

    return text


def generate_tree_story(
    user_name: str,
    user_age: int,
    tree_emotion: TreeEmotion,
    human_mapping: HumanEmotionMapping,
    physiology: TreePhysiology,
    inference: EmotionInferenceResult,
    model_name: str = GEMINI_MODEL_NAME,
    safety_settings: Optional[dict] = None,
) -> str:
    try:
        client = _build_client()
    except Exception as exc:
        raise GeminiStoryError(kind="config_missing", message=str(exc)) from exc

    prompt = build_story_prompt(
        user_name=user_name,
        user_age=user_age,
        tree_emotion=tree_emotion,
        human_mapping=human_mapping,
        physiology=physiology,
        inference=inference,
    )

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=GENERATION_CONFIG,
        )
    except Exception as exc:
        message = str(exc)
        lower = message.lower()
        if "not_found" in lower or "404" in lower:
            kind = "model_not_available"
        elif "429" in lower or "rate" in lower or "exceeded" in lower:
            kind = "rate_limited"
        elif "timeout" in lower or "timed out" in lower or "network" in lower or "connection" in lower:
            kind = "network_error"
        else:
            kind = "unknown"
        raise GeminiStoryError(kind=kind, message=message) from exc

    if not response or not getattr(response, "text", None):
        raise GeminiStoryError(
            kind="empty_response",
            message="Gemini returned an empty response for the story request.",
        )

    return response.text.strip()
