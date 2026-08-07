"""
Player State Management

Tracks playback status, position, volume, and state transitions.
Thread-safe implementation for decoupled audio/UI communication.
"""

import threading
from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Optional, Callable, List
import logging

logger = logging.getLogger(__name__)


class PlaybackStatus(Enum):
    """Playback state enumeration."""
    STOPPED = auto()
    PLAYING = auto()
    PAUSED = auto()
    BUFFERING = auto()
    ERROR = auto()


class RepeatMode(Enum):
    """Repeat mode states."""
    OFF = auto()
    ALL = auto()  # Loop entire queue
    ONE = auto()  # Loop current track


@dataclass
class PlayerState:
    """
    Thread-safe player state container.
    
    Attributes:
        status: Current playback status
        current_track_id: Database ID of currently playing track
        current_position_ms: Current playback position in milliseconds
        current_duration_ms: Total duration of current track in milliseconds
        volume: Master volume level (0.0 - 1.0)
        shuffle_enabled: Whether shuffle mode is active
        repeat_mode: Current repeat mode setting
        crossfade_duration: Crossfade duration in seconds (0-12)
        eq_gains: 10-band equalizer gains in dB (-12 to +12)
        queue: List of track IDs in the playback queue
        queue_index: Current position in the queue
    """
    status: PlaybackStatus = PlaybackStatus.STOPPED
    current_track_id: Optional[int] = None
    current_position_ms: int = 0
    current_duration_ms: int = 0
    volume: float = 0.75
    shuffle_enabled: bool = False
    repeat_mode: RepeatMode = RepeatMode.OFF
    crossfade_duration: float = 0.0
    eq_gains: List[float] = field(default_factory=lambda: [0.0] * 10)
    queue: List[int] = field(default_factory=list)
    queue_index: int = 0
    
    def __post_init__(self):
        self._lock = threading.RLock()
        self._listeners: List[Callable[['PlayerState'], None]] = []
    
    def update(self, **kwargs):
        """Update state fields and notify listeners."""
        with self._lock:
            for key, value in kwargs.items():
                if hasattr(self, key):
                    setattr(self, key, value)
            self._notify_listeners()
    
    def add_listener(self, callback: Callable[['PlayerState'], None]):
        """Register a state change listener."""
        with self._lock:
            self._listeners.append(callback)
    
    def remove_listener(self, callback: Callable[['PlayerState'], None]):
        """Remove a state change listener."""
        with self._lock:
            if callback in self._listeners:
                self._listeners.remove(callback)
    
    def _notify_listeners(self):
        """Notify all registered listeners of state changes."""
        for listener in self._listeners:
            try:
                listener(self)
            except Exception as e:
                logger.error(f"Error notifying listener: {e}")
    
    def get_position_seconds(self) -> float:
        """Get current position in seconds."""
        return self.current_position_ms / 1000.0
    
    def get_duration_seconds(self) -> float:
        """Get total duration in seconds."""
        return self.current_duration_ms / 1000.0
    
    def get_progress_percent(self) -> float:
        """Get playback progress as percentage (0-100)."""
        if self.current_duration_ms == 0:
            return 0.0
        return (self.current_position_ms / self.current_duration_ms) * 100.0
    
    def is_playing(self) -> bool:
        """Check if currently playing."""
        return self.status == PlaybackStatus.PLAYING
    
    def is_stopped(self) -> bool:
        """Check if currently stopped."""
        return self.status == PlaybackStatus.STOPPED
    
    def is_paused(self) -> bool:
        """Check if currently paused."""
        return self.status == PlaybackStatus.PAUSED
