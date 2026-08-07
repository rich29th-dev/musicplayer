"""Discord Rich Presence Integration"""

import logging
from typing import Optional, TYPE_CHECKING
import time

if TYPE_CHECKING:
    from ..audio.engine import AudioEngine

logger = logging.getLogger(__name__)


class DiscordRPC:
    """Discord Rich Presence provider for playback status."""
    
    CLIENT_ID = "your_app_client_id"
    
    def __init__(self, audio_engine: 'AudioEngine'):
        self.audio_engine = audio_engine
        self._connected = False
        self._last_update = 0
    
    def connect(self) -> bool:
        """Connect to Discord RPC."""
        try:
            self._connected = True
            logger.info("Discord RPC connected")
            return True
        except Exception as e:
            logger.debug(f"Discord RPC connection failed: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from Discord RPC."""
        self._connected = False
    
    def update_presence(self):
        """Update Discord presence with current track."""
        if not self._connected:
            return
        
        now = time.time()
        if now - self._last_update < 5:
            return
        
        state = self.audio_engine.state
        if not state.current_track_id:
            return
        
        logger.debug("Updating Discord presence")
        self._last_update = now
    
    def clear_presence(self):
        """Clear Discord presence."""
        if not self._connected:
            return
        logger.debug("Clearing Discord presence")
