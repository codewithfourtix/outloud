# outloud

Text to speech that just works.

```python
from outloud import speak

speak("Hello, world.")
```

That's the whole tutorial. No API key, no account, no configuration, no
internet after the first run. Free, offline, MIT licensed.

## Install

```
pip install outloud
```

The first time you speak, outloud downloads its voice model (~200 MB, one
time). After that everything runs 100% locally on your CPU — no data ever
leaves your machine.

## Use it

**Say something:**

```python
from outloud import speak

speak("It works out of the box.")
```

**Save to a file** (`.wav`, `.mp3`, `.flac` or `.ogg` — picked from the
extension):

```python
from outloud import save

save("This is now an audio file.", "hello.mp3")
```

**Read anything, any length.** Long text is split at sentence boundaries and
playback starts within a couple of seconds while the rest is still being
synthesized in the background:

```python
speak(open("article.txt", encoding="utf-8").read())
```

**Don't block / interrupt:**

```python
playback = speak("A long announcement...", block=False)
# ...do other things...
playback.stop()   # or playback.wait()
```

**Pick a voice or speed:**

```python
from outloud import speak, voices

print(voices())            # 54 voices, e.g. 'af_heart', 'am_adam', 'bf_emma'
speak("A bit faster, please.", voice="am_adam", speed=1.3)
```

That's the entire API: `speak`, `save`, `stop`, `voices`.

## Give your AI a voice

outloud is an easy way to make any chatbot or agent talk:

```python
from openai import OpenAI      # or anthropic, or anything else
from outloud import speak

reply = client.chat.completions.create(...).choices[0].message.content
speak(reply)
```

## How it works

outloud runs [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), an
82M-parameter open-weight TTS model (Apache-2.0), via
[kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) on the ONNX
runtime. On an ordinary laptop CPU it synthesizes about twice as fast as
realtime — fast enough to stream long text without gaps.

Model files are cached in `~/.cache/outloud` (override with the
`OUTLOUD_CACHE` environment variable).

## Good to know

- **Python** 3.10+ on Windows, macOS or Linux.
- **English-first.** The default voices are English (American and British).
  Kokoro has experimental support for other languages; broader language
  support is on the roadmap.
- **`speak()` needs speakers.** On a headless server, use `save()` — playback
  is the only part that needs an audio device.
- **Disk:** ~200 MB for the model, downloaded once.

## Contributing

Issues and pull requests are welcome. The codebase is intentionally small —
five modules, no framework — so it's an easy first contribution.

```
git clone https://github.com/codewithfourtix/outloud.git
cd outloud
python -m venv .venv && .venv/Scripts/activate   # or source .venv/bin/activate
pip install -e . pytest
pytest
```

## License

MIT. The Kokoro model weights are Apache-2.0 by
[hexgrad](https://huggingface.co/hexgrad/Kokoro-82M); model files are
downloaded from the kokoro-onnx release mirrors.
