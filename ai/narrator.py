from __future__ import annotations

import asyncio
import os
import time
import uuid
from pathlib import Path

import edge_tts


DEFAULT_VOICE = "en-US-JennyNeural"


async def _synthesize_async(text: str, output_path: Path, voice: str) -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice)
    await communicate.save(str(output_path))


def narrate_story_to_mp3(
    text: str,
    output_dir: str | os.PathLike[str],
    voice: str = DEFAULT_VOICE,
) -> Path:
    if not text.strip():
        raise ValueError("Cannot synthesize an empty story.")

    output_dir_path = Path(output_dir)
    output_dir_path.mkdir(parents=True, exist_ok=True)

    timestamp = int(time.time())
    identifier = uuid.uuid4().hex[:8]
    filename = f"tree_story_{timestamp}_{identifier}.mp3"
    output_path = output_dir_path / filename

    try:
        asyncio.run(_synthesize_async(text=text, output_path=output_path, voice=voice))
    except RuntimeError:
        loop = asyncio.new_event_loop()
        try:
            asyncio.set_event_loop(loop)
            loop.run_until_complete(
                _synthesize_async(text=text, output_path=output_path, voice=voice)
            )
        finally:
            loop.close()
            asyncio.set_event_loop(None)

    return output_path
