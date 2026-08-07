"""
Premium Local-First Offline Windows Music Player
Main Entry Point

This module initializes the application lifecycle, bootstrapping:
1. Audio Engine (Phase 1)
2. Database Layer (Phase 2)
3. UI Framework (Phase 3)
4. OS Integration (Phase 4)
"""

import sys
import asyncio
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('music_player.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


async def main():
    """Main application entry point."""
    logger.info("Starting Premium Offline Music Player...")
    
    # Phase 1: Initialize Audio Engine
    logger.info("Phase 1: Initializing Audio Engine...")
    from src.audio.engine import AudioEngine
    audio_engine = AudioEngine()
    await audio_engine.initialize()
    
    # Phase 2: Initialize Database Layer
    logger.info("Phase 2: Initializing Database Layer...")
    from src.database.manager import DatabaseManager
    db_manager = DatabaseManager()
    await db_manager.initialize()
    
    # Phase 3: Initialize UI
    logger.info("Phase 3: Initializing UI Framework...")
    from src.ui.application import Application
    app = Application(audio_engine, db_manager)
    
    # Phase 4: Initialize OS Integration
    logger.info("Phase 4: Initializing OS Integration...")
    from src.os_integration.smtc import SMTCHandler
    from src.os_integration.hotkeys import GlobalHotkeyManager
    from src.os_integration.discord_rpc import DiscordRPC
    
    smtc_handler = SMTCHandler(audio_engine)
    hotkey_manager = GlobalHotkeyManager(audio_engine)
    discord_rpc = DiscordRPC(audio_engine)
    
    # Start filesystem watcher
    from src.database.filesystem_watcher import FileSystemWatcher
    fs_watcher = FileSystemWatcher(db_manager)
    await fs_watcher.start()
    
    # Run application
    logger.info("Application started successfully.")
    await app.run()
    
    # Cleanup on exit
    logger.info("Shutting down...")
    await fs_watcher.stop()
    await audio_engine.shutdown()
    await db_manager.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Application terminated by user.")
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        sys.exit(1)
