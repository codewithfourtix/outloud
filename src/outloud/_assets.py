"""One-time download and caching of the voice model files (~200 MB total)."""

from __future__ import annotations

import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

_RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"

# fp16 over int8: on CPUs we benchmarked, int8 runs ~5x slower than realtime
# while fp16 is ~2x faster than realtime at half the fp32 download size.
MODEL_FILE = "kokoro-v1.0.fp16.onnx"
VOICES_FILE = "voices-v1.0.bin"

_URLS = {
    MODEL_FILE: f"{_RELEASE}/{MODEL_FILE}",
    VOICES_FILE: f"{_RELEASE}/{VOICES_FILE}",
}


def cache_dir() -> Path:
    """Where model files live. Override with the OUTLOUD_CACHE env var."""
    override = os.environ.get("OUTLOUD_CACHE")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".cache" / "outloud"


def _progress_hook(name: str):
    last_percent = -10

    def hook(blocks: int, block_size: int, total: int) -> None:
        nonlocal last_percent
        if total <= 0:
            return
        percent = min(100, blocks * block_size * 100 // total)
        if percent >= last_percent + 10:
            last_percent = percent
            sys.stderr.write(f"\routloud: downloading {name}... {percent}%")
            sys.stderr.flush()

    return hook


def _download(name: str, url: str, dest: Path) -> None:
    tmp = dest.with_suffix(dest.suffix + ".part")
    try:
        urllib.request.urlretrieve(url, tmp, reporthook=_progress_hook(name))
        sys.stderr.write("\n")
        tmp.replace(dest)
    except (urllib.error.URLError, OSError) as exc:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(
            f"outloud could not download the voice model ({name}).\n"
            f"Check your internet connection and try again — this download only\n"
            f"happens once. If the problem persists, download the file manually:\n"
            f"  {url}\n"
            f"and place it at:\n"
            f"  {dest}"
        ) from exc


def ensure_assets() -> tuple[Path, Path]:
    """Return (model_path, voices_path), downloading them on first use."""
    directory = cache_dir()
    directory.mkdir(parents=True, exist_ok=True)
    for name, url in _URLS.items():
        dest = directory / name
        if not dest.exists():
            sys.stderr.write(
                f"outloud: first run - fetching {name} (one-time download)\n"
            )
            _download(name, url, dest)
    return directory / MODEL_FILE, directory / VOICES_FILE
