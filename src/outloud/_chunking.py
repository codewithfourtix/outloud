"""Split long text into sentence-aligned chunks the engine can pace well."""

from __future__ import annotations

import re

# End-of-sentence punctuation, optionally followed by closing quotes/brackets,
# then whitespace. Lookbehind keeps the punctuation attached to the sentence.
_SENTENCE_END = re.compile(r"(?<=[.!?…])[\"'”’)\]]*\s+")
_WHITESPACE = re.compile(r"\s+")

DEFAULT_MAX_CHARS = 300


def split_text(text: str, max_chars: int = DEFAULT_MAX_CHARS) -> list[str]:
    """Split text into chunks of at most ``max_chars``, on sentence boundaries
    where possible, falling back to commas and then spaces for run-on text.
    """
    text = _WHITESPACE.sub(" ", text).strip()
    if not text:
        return []

    chunks: list[str] = []
    current = ""
    for sentence in _SENTENCE_END.split(text):
        sentence = sentence.strip()
        if not sentence:
            continue
        if len(sentence) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(_hard_split(sentence, max_chars))
        elif not current:
            current = sentence
        elif len(current) + 1 + len(sentence) <= max_chars:
            current = f"{current} {sentence}"
        else:
            chunks.append(current)
            current = sentence
    if current:
        chunks.append(current)
    return chunks


def _hard_split(sentence: str, max_chars: int) -> list[str]:
    """Break an over-long sentence at commas, then at spaces as a last resort."""
    pieces: list[str] = []
    current = ""
    for part in re.split(r"(?<=[,;:])\s+", sentence):
        while len(part) > max_chars:
            cut = part.rfind(" ", 0, max_chars)
            if cut <= 0:
                cut = max_chars
            head, part = part[:cut].strip(), part[cut:].strip()
            if current:
                pieces.append(current)
                current = ""
            if head:
                pieces.append(head)
        if not current:
            current = part
        elif len(current) + 1 + len(part) <= max_chars:
            current = f"{current} {part}"
        else:
            pieces.append(current)
            current = part
    if current:
        pieces.append(current)
    return pieces
