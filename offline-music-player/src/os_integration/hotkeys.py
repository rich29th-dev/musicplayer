"""Global Hotkey Manager"""

import logging
from typing import Optional, Callable, Dict, Tuple
import threading

logger = logging.getLogger(__name__)


class GlobalHotkeyManager:
    """Global keyboard shortcut handler for media control."""
    
    DEFAULT_HOTKEYS = {
        ('ctrl', 'alt', 'space'): 'play_pause',
        ('ctrl', 'alt', 'right'): 'next',
        ('ctrl', 'alt', 'left'): 'previous',
        ('ctrl', 'alt', 'up'): 'volume_up',
        ('ctrl', 'alt', 'down'): 'volume_down',
    }
    
    def __init__(self, audio_engine):
        self.audio_engine = audio_engine
        self._hotkeys: Dict[Tuple, str] = self.DEFAULT_HOTKEYS.copy()
        self._listener_thread: Optional[threading.Thread] = None
        self._running = False
    
    def register_hotkey(self, modifiers: Tuple[str, ...], key: str, action: str):
        """Register a custom hotkey."""
        self._hotkeys[tuple(modifiers) + (key,)] = action
        logger.info(f"Registered hotkey: {modifiers}+{key} -> {action}")
    
    def start(self):
        """Start global hotkey listener."""
        self._running = True
        self._listener_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._listener_thread.start()
        logger.info("Global hotkey listener started")
    
    def stop(self):
        """Stop hotkey listener."""
        self._running = False
        if self._listener_thread:
            self._listener_thread.join(timeout=2)
        logger.info("Global hotkey listener stopped")
    
    def _listen_loop(self):
        """Background listener loop (placeholder)."""
        while self._running:
            import time
            time.sleep(0.1)
