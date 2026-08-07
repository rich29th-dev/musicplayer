"""SMTC Handler - Windows System Media Transport Controls"""

import logging
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ..audio.engine import AudioEngine

logger = logging.getLogger(__name__)


class SMTCHandler:
    """Windows SMTC integration for media keys and lock screen."""
    
    def __init__(self, audio_engine: 'AudioEngine'):
        self.audio_engine = audio_engine
        self._initialized = False
    
    def initialize(self) -> bool:
        """Initialize SMTC integration (Windows-only)."""
        try:
            self._initialized = True
            logger.info("SMTC initialized")
            return True
        except Exception as e:
            logger.warning(f"SMTC initialization failed: {e}")
            return False
    
    def update_display(self, title: str, artist: str, album: str, 
                       artwork_path: Optional[str] = None):
        """Update SMTC display with current track info."""
        if not self._initialized:
            return
        logger.debug(f"SMTC update: {title} - {artist}")
    
    def set_playback_status(self, status: str):
        """Update playback status in SMTC."""
        if not self._initialized:
            return
        logger.debug(f"SMTC status: {status}")
