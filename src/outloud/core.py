"""The public API: speak(), save(), stop(), voices()."""

from __future__ import annotations

import sys
import threading
from pathlib import Path

from outloud._chunking import split_text
from outloud._engine import DEFAULT_VOICE, list_voices, synthesize
from outloud._playback import Playback

_current_lock = threading.Lock()
_current: Playback | None = None

_SAVE_FORMATS = (".wav", ".mp3", ".flac", ".ogg")
_PAUSE_BETWEEN_CHUNKS = 0.15  # seconds of silence stitched between chunks
# The first thing spoken is kept short so audio starts as soon as possible;
# later chunks stay large for better pacing.
_FIRST_CHUNK_MAX_CHARS = 100


def speak(
    text: str,
    *,
    voice: str = DEFAULT_VOICE,
    speed: float = 1.0,
    block: bool = True,
) -> Playback:
    """Speak text out loud.

    Handles any length of text: it is split into sentence-sized chunks and
    playback starts as soon as the first chunk is ready, while the rest is
    still being synthesized in the background.

    Args:
        text: What to say.
        voice: Voice name (see ``outloud.voices()``).
        speed: 1.0 is normal; 1.5 is half again as fast, 0.8 is slower.
        block: If True (default), return after the audio finishes playing.
            If False, return immediately with a handle: call ``.wait()`` to
            block later or ``.stop()`` to cancel.
    """
    global _current
    chunks = split_text(str(text))
    if chunks:
        chunks = split_text(chunks[0], max_chars=_FIRST_CHUNK_MAX_CHARS) + chunks[1:]
    playback = Playback()
    with _current_lock:
        if _current is not None:
            _current.stop()
        _current = playback

    if not chunks:
        playback._done.set()
        return playback

    def produce() -> None:
        try:
            for chunk in chunks:
                if playback._stopped.is_set():
                    break
                samples, sample_rate = synthesize(chunk, voice=voice, speed=speed)
                if len(samples) and not playback._feed(samples, sample_rate):
                    break
        except BaseException as exc:
            playback._fail(exc)
        finally:
            playback._finish_feeding()

    playback._start()
    threading.Thread(target=produce, name="outloud-synthesis", daemon=True).start()
    if block:
        playback.wait()
    return playback


def save(
    text: str,
    path: str | Path,
    *,
    voice: str = DEFAULT_VOICE,
    speed: float = 1.0,
) -> Path:
    """Synthesize text and write it to an audio file.

    The format comes from the file extension: .wav, .mp3, .flac or .ogg.
    Returns the path written.
    """
    import numpy as np
    import soundfile as sf

    destination = Path(path)
    if destination.suffix.lower() not in _SAVE_FORMATS:
        supported = ", ".join(_SAVE_FORMATS)
        raise ValueError(
            f"Can't tell the audio format from {destination.name!r} — "
            f"use one of these extensions: {supported}"
        )

    chunks = split_text(str(text))
    if not chunks:
        raise ValueError("There is no text to speak.")

    parts: list[np.ndarray] = []
    sample_rate = 24000
    show_progress = len(chunks) > 4
    for i, chunk in enumerate(chunks, start=1):
        samples, sample_rate = synthesize(chunk, voice=voice, speed=speed)
        parts.append(np.asarray(samples, dtype=np.float32))
        parts.append(np.zeros(int(sample_rate * _PAUSE_BETWEEN_CHUNKS), np.float32))
        if show_progress:
            sys.stderr.write(f"\routloud: synthesizing... {i}/{len(chunks)}")
            sys.stderr.flush()
    if show_progress:
        sys.stderr.write("\n")

    audio = np.concatenate(parts[:-1])  # drop the trailing pause
    sf.write(str(destination), audio, sample_rate)
    return destination


def stop() -> None:
    """Stop whatever outloud is currently speaking."""
    with _current_lock:
        if _current is not None:
            _current.stop()


def voices() -> list[str]:
    """List available voice names."""
    return list_voices()
