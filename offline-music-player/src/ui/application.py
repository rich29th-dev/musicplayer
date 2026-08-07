"""Main Application Class"""

import asyncio
import logging

logger = logging.getLogger(__name__)


class Application:
    """Main application coordinator."""
    
    def __init__(self, audio_engine, db_manager):
        self.audio_engine = audio_engine
        self.db_manager = db_manager
        self._main_window = None
        self._running = False
    
    async def run(self):
        """Run the application main loop."""
        logger.info("Starting application...")
        self._running = True
        
        try:
            from .main_window import MainWindow
            self._main_window = MainWindow(self.audio_engine, self.db_manager)
            self.audio_engine.state.add_listener(self._on_audio_state_changed)
            
            while self._running:
                await asyncio.sleep(0.1)
        except Exception as e:
            logger.exception(f"Application error: {e}")
            raise
        finally:
            await self.shutdown()
    
    async def shutdown(self):
        """Gracefully shutdown the application."""
        logger.info("Shutting down application...")
        self._running = False
        if self._main_window:
            await self._main_window.close()
    
    def _on_audio_state_changed(self, state):
        """Handle audio state changes."""
        if self._main_window:
            self._main_window.update_player_state(state)
