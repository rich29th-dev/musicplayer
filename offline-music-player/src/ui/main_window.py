"""Main Window Component - 3-column layout"""

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..audio.engine import AudioEngine
    from ..database.manager import DatabaseManager

logger = logging.getLogger(__name__)


class MainWindow:
    """
    Main application window with 3-column layout:
    - Left: Navigation panel (Acrylic)
    - Center: Main content workspace (Mica)
    - Right: Context sidebar (collapsible)
    """
    
    def __init__(self, audio_engine: 'AudioEngine', db_manager: 'DatabaseManager'):
        self.audio_engine = audio_engine
        self.db_manager = db_manager
        logger.debug("MainWindow initialized")
    
    async def close(self):
        """Close the main window."""
        logger.debug("MainWindow closing")
    
    def update_player_state(self, state):
        """Update UI with current player state."""
        pass
