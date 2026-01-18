# Human–Tree Emotional Narrative AI
Working Link
https://akshatsao-emotion-tree-app-umt93e.streamlit.app/

Human–Tree Emotional Narrative AI is an interactive application where a tree narrates its lived experience to a human listener. The system interprets simulated tree physiology, infers a tree emotion, maps it to a human emotional mirror, generates a personalized narrative with Gemini, and voices it through Edge Text-to-Speech in a Streamlit interface.

The goal is to explore sustainability, human–nature empathy, and explainable AI in a way that is both technically solid and emotionally resonant.

## Architecture Overview

The project is organized as a small, layered system with clear separation between inference, generation, narration, and UI.

```text
tree_emotion_ai/
├── app.py
├── core/
│   ├── factors.py
│   ├── emotion_inference.py
│   └── human_mapping.py
├── ai/
│   ├── story_generator.py
│   └── narrator.py
├── utils/
│   ├── randomizer.py
│   └── validators.py
├── outputs/
│   └── audio/
├── requirements.txt
└── README.md
```

- `core/` holds the normalized physiology model and the deterministic, rule-based tree emotion inference, as well as the mapping from tree emotions to human emotional mirrors.
- `ai/` wraps Gemini for narrative generation and Edge TTS for narration, hiding external API details behind clean functions.
- `utils/` contains user input validation and a random scenario generator used by the demo interface.
- `app.py` wires everything together in a recruiter-friendly Streamlit app without embedding business logic.

## Tree Physiology and Emotion Inference

The system represents tree physiology as bounded numeric factors between 0.0 and 1.0 rather than raw sensor values.

Internal factors:
- Sap flow
- Growth rate
- Canopy temperature delta
- Chlorophyll activity

External factors:
- Vapor pressure deficit (VPD)
- Soil moisture tension
- Light exposure
- Soil electrical conductivity (EC)

These are wrapped in a `TreePhysiology` structure in [factors.py](file:///c:/Users/aksha/Desktop/tree_emotion_ai/core/factors.py). The inference engine in [emotion_inference.py](file:///c:/Users/aksha/Desktop/tree_emotion_ai/core/emotion_inference.py) applies a small, explicit rule set to classify the tree into high-level emotional states:

- `panic`: High atmospheric dryness with weak sap flow.
- `heat_stress`: Warm canopy under strong light and dry air.
- `sickness`: Waterlogged or saline soil combined with low transport and vitality.
- `thriving`: Positive growth in balanced environmental conditions.
- `calm`: Gentle conditions without strong stress or aggressive growth.

Each inference returns both a `TreeEmotion` label and a natural-language explanation string, making the decision path easy to understand and audit. The same module also assembles a qualitative description of the tree's bodily experience that feeds into the narrative prompt.

## Tree Emotion → Human Emotion Mapping

The module [human_mapping.py](file:///c:/Users/aksha/Desktop/tree_emotion_ai/core/human_mapping.py) defines a dedicated mapping layer from tree emotions to human-facing emotions:

- `panic` → anxiety
- `heat_stress` → burnout
- `sickness` → exhaustion
- `thriving` → contentment
- `calm` → balance

Each mapping includes a concise human-readable description that is displayed in the UI and referenced by the story generator, helping users immediately connect the tree's state to their own inner experience.

## Narrative Generation with Gemini

The Gemini integration lives in [story_generator.py](file:///c:/Users/aksha/Desktop/tree_emotion_ai/ai/story_generator.py).

Key design points:

- Uses the official `google-genai` client, targeting the `v1` Gemini API.
- Default model is `gemini-1.5-flash-001`, chosen for stability on free-tier usage.
- Accepts the user name and age, the inferred tree emotion, the mapped human emotion, and a description of the tree’s bodily state.
- Builds a prompt that:
  - Enforces first-person narration by the tree.
  - Enforces second-person address to the listener.
  - Avoids all references to sensors, numbers, models, or technology.
  - Expresses emotion through thirst, heat, stillness, growth, and time.
  - Encourages sustainability metaphors and a calm, reflective tone.
  - Targets roughly four to five minutes of spoken narration via generation config.
- Wraps Gemini calls in explicit error handling so that:
  - Model availability, rate limiting, and network issues surface as clear error kinds.
  - A deterministic, built-in fallback narrative is generated if Gemini cannot respond.

The generator returns plain text, ready for both on-screen display and voice synthesis.

## Narration with Edge TTS

The narration layer in [narrator.py](file:///c:/Users/aksha/Desktop/tree_emotion_ai/ai/narrator.py) uses the `edge-tts` library to synthesize the story into an MP3 file.

- Default voice is `en-US-JennyNeural`.
- Audio files are saved under [outputs/audio](file:///c:/Users/aksha/Desktop/tree_emotion_ai/outputs/audio/), with timestamped filenames suitable for demos.
- Asynchronous TTS calls are wrapped in a safe helper that can be invoked from the synchronous Streamlit pipeline.

The resulting file path is passed back to the UI, which exposes it via an audio player.

## Streamlit Frontend

The Streamlit app in [app.py](file:///c:/Users/aksha/Desktop/tree_emotion_ai/app.py) is structured for recruiter demos:

Sections:

1. User Info
   - Name (text input)
   - Age (number input)
2. Mode Selection
   - Manual input
   - Random scenario
3. Tree State (Manual)
   - Sliders for sap flow, VPD, canopy warmth, soil tension, and growth.
4. Tree State (Random)
   - Uses the random scenario generator in [randomizer.py](file:///c:/Users/aksha/Desktop/tree_emotion_ai/utils/randomizer.py) to sample plausible physiological states tied to plausible emotions.
5. Output Panel
   - Tree emotion 🌳
   - Human emotion 🧠
   - Generated story 📜
   - Audio playback 🔊

The app includes clear headings, a primary action button, a loading spinner around the narrative pipeline, and user-friendly error messages if inputs are invalid or external services are misconfigured.

## How to Run Locally

Prerequisites:
- Python 3.10 or later
- A Google API key with access to Gemini (`GOOGLE_API_KEY` environment variable)

Setup steps:

```bash
cd tree_emotion_ai
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Configure your Gemini key:

```bash
export GOOGLE_API_KEY="your_api_key_here"  # Windows PowerShell: $env:GOOGLE_API_KEY="your_api_key_here"
```

Run the Streamlit app:

```bash
streamlit run app.py
```

Then open the provided local URL in a browser. Enter your name and age, choose either manual or random mode, and generate a narrative. The app will infer emotions, display the story, and produce an MP3 narration you can play inline.

## Why This Project Matters

This project sits at the intersection of:

- AI and sustainability: It turns abstract environmental states into relatable emotional narratives, encouraging empathy for non-human life.
- Human–computer interaction: It explores how people relate to embodied, emotionally grounded stories rather than raw data.
- Explainable AI: The rule-based inference engine and explicit emotion mappings make it easy to understand why a particular narrative tone was chosen.

For recruiters and technical interviewers, it demonstrates the ability to:

- Design and implement a modular, layered architecture with clear separation of concerns.
- Integrate large language models and speech synthesis into a cohesive user experience.
- Build an explainable decision pipeline around an LLM instead of hiding logic inside prompts.
- Deliver a polished, story-driven demo that communicates both technical skill and product thinking.

## Resume-Ready Description

Designed and implemented a Human–Tree Emotional Narrative AI system that transforms simulated tree physiology into emotionally grounded narratives. Built a rule-based inference engine to map normalized environmental factors to tree emotions, correlated them with human emotional states, and orchestrated Gemini-based story generation and Edge TTS narration behind a Streamlit interface. Emphasized modular architecture, explainability, and recruiter-ready UX to showcase applied AI, sustainability, and human–computer interaction skills.

