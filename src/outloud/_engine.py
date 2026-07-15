"""Lazy singleton around the Kokoro ONNX engine."""

from __future__ import annotations

import threading

DEFAULT_VOICE = "af_heart"
DEFAULT_LANG = "en-us"

_lock = threading.Lock()
_engine = None


def get_engine():
    """Load the engine on first use (downloads model files if needed)."""
    global _engine
    with _lock:
        if _engine is None:
            from kokoro_onnx import Kokoro

            from outloud._assets import ensure_assets

            model_path, voices_path = ensure_assets()
            _engine = Kokoro(str(model_path), str(voices_path))
        return _engine


def synthesize(text: str, voice: str = DEFAULT_VOICE, speed: float = 1.0):
    """Synthesize one chunk of text. Returns (float32 samples, sample_rate)."""
    engine = get_engine()
    try:
        return engine.create(text, voice=voice, speed=speed, lang=DEFAULT_LANG)
    except Exception as exc:
        known = ", ".join(sorted(engine.get_voices()))
        if voice not in engine.get_voices():
            raise ValueError(
                f"Unknown voice {voice!r}. Available voices: {known}"
            ) from exc
        raise


def list_voices() -> list[str]:
    return sorted(get_engine().get_voices())
