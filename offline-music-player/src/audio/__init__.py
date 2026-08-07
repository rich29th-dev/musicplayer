"""
Audio Engine Module
Phase 1: Foundational Audio Kernel

Provides:
- Multi-format codec support (MP3, M4A, FLAC, WAV, etc.)
- Gapless playback with dual-buffer streaming
- WASAPI Exclusive Mode & ASIO driver integration
- Crossfader engine (1-12 seconds)
- ReplayGain loudness normalization
- 10-band graphic equalizer (32Hz - 16kHz)
"""

from .engine import AudioEngine
from .decoder import AudioDecoder
from .dsp import Equalizer, Crossfader, ReplayGain
from .player_state import PlayerState, PlaybackStatus

__all__ = [
    'AudioEngine',
    'AudioDecoder',
    'Equalizer',
    'Crossfader',
    'ReplayGain',
    'PlayerState',
    'PlaybackStatus',
]
