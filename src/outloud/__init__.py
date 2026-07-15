"""outloud — text to speech that just works.

    from outloud import speak
    speak("Hello, world.")
"""

from outloud.core import save, speak, stop, voices

__version__ = "0.1.0"

__all__ = ["speak", "save", "stop", "voices", "__version__"]
