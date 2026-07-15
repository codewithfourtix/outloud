"""Streaming audio playback: play chunks as they arrive from the engine."""

from __future__ import annotations

import queue
import threading

import numpy as np

# Small queue so synthesis stays only a chunk or two ahead of playback.
_QUEUE_SIZE = 2
# Write audio in short blocks so stop() takes effect quickly mid-sentence.
_BLOCK_SECONDS = 0.25

_SENTINEL = None


class Playback:
    """Handle for in-progress speech.

    ``wait()`` blocks until playback finishes; ``stop()`` cancels it.
    Created by ``outloud.speak`` — not meant to be constructed directly.
    """

    def __init__(self) -> None:
        self._queue: queue.Queue = queue.Queue(maxsize=_QUEUE_SIZE)
        self._stopped = threading.Event()
        self._done = threading.Event()
        self._error: BaseException | None = None
        self._thread = threading.Thread(
            target=self._play_loop, name="outloud-playback", daemon=True
        )

    # -- used by outloud.core ------------------------------------------------

    def _start(self) -> None:
        self._thread.start()

    def _feed(self, samples, sample_rate: int) -> bool:
        """Queue a chunk for playback. Returns False if playback was stopped."""
        item = (np.asarray(samples, dtype=np.float32), sample_rate)
        while not self._stopped.is_set():
            try:
                self._queue.put(item, timeout=0.1)
                return True
            except queue.Full:
                continue
        return False

    def _finish_feeding(self) -> None:
        while True:
            try:
                self._queue.put(_SENTINEL, timeout=0.1)
                return
            except queue.Full:
                if self._stopped.is_set():
                    return

    def _fail(self, error: BaseException) -> None:
        self._error = error
        self.stop()

    # -- public --------------------------------------------------------------

    def wait(self) -> None:
        """Block until all queued speech has finished playing."""
        self._done.wait()
        if self._error is not None:
            raise self._error

    def stop(self) -> None:
        """Stop playback immediately and discard anything not yet spoken."""
        self._stopped.set()
        while True:  # unblock the feeder and the player
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break

    @property
    def playing(self) -> bool:
        return self._thread.is_alive() and not self._done.is_set()

    # -- internals -----------------------------------------------------------

    def _play_loop(self) -> None:
        stream = None
        try:
            import sounddevice as sd

            while not self._stopped.is_set():
                try:
                    item = self._queue.get(timeout=0.1)
                except queue.Empty:
                    continue
                if item is _SENTINEL:
                    break
                samples, sample_rate = item
                if stream is None or stream.samplerate != sample_rate:
                    if stream is not None:
                        stream.stop()
                        stream.close()
                    stream = sd.OutputStream(
                        samplerate=sample_rate, channels=1, dtype="float32"
                    )
                    stream.start()
                block = max(1, int(sample_rate * _BLOCK_SECONDS))
                for i in range(0, len(samples), block):
                    if self._stopped.is_set():
                        break
                    stream.write(np.ascontiguousarray(samples[i : i + block]))
        except BaseException as exc:  # surfaced to the caller via wait()
            if self._error is None:
                self._error = exc
            self._stopped.set()
        finally:
            if stream is not None:
                try:
                    stream.stop()
                    stream.close()
                except Exception:
                    pass
            self._done.set()
