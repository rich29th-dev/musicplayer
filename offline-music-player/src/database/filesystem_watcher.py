"""
Filesystem Watcher Module

Monitors selected directories for audio file changes:
- File additions (new music files)
- File deletions (removed from library)
- File modifications (tag updates)
- File renames/moves

Uses watchdog library for cross-platform filesystem events.
"""

import asyncio
import os
from pathlib import Path
from typing import Optional, List, Set, Callable
import logging
import time

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler, FileCreatedEvent, FileDeletedEvent, FileModifiedEvent, FileMovedEvent
except ImportError:
    Observer = None
    FileSystemEventHandler = object
    logger = logging.getLogger(__name__)
    logger.warning("watchdog not installed. Filesystem watching disabled.")

from .models import Track
from .tag_parser import TagParser

logger = logging.getLogger(__name__)


class AudioFileHandler(FileSystemEventHandler):
    """Handles filesystem events for audio files."""
    
    SUPPORTED_EXTENSIONS = {'.mp3', '.m4a', '.aac', '.ogg', '.wma', 
                           '.flac', '.alac', '.wav', '.aiff', '.dsf', '.dff'}
    
    def __init__(self, callback_manager: 'FileSystemWatcher'):
        super().__init__()
        self.callback_manager = callback_manager
    
    def _is_audio_file(self, path: str) -> bool:
        """Check if file has a supported audio extension."""
        return Path(path).suffix.lower() in self.SUPPORTED_EXTENSIONS
    
    def on_created(self, event):
        """Handle file creation events."""
        if event.is_directory:
            return
        
        if self._is_audio_file(event.src_path):
            logger.info(f"Audio file created: {event.src_path}")
            # Debounce - wait a bit for file to finish writing
            asyncio.run_coroutine_threadsafe(
                self.callback_manager._handle_file_added(event.src_path),
                self.callback_manager._loop
            )
    
    def on_deleted(self, event):
        """Handle file deletion events."""
        if event.is_directory:
            return
        
        if self._is_audio_file(event.src_path):
            logger.info(f"Audio file deleted: {event.src_path}")
            asyncio.run_coroutine_threadsafe(
                self.callback_manager._handle_file_removed(event.src_path),
                self.callback_manager._loop
            )
    
    def on_modified(self, event):
        """Handle file modification events."""
        if event.is_directory:
            return
        
        if self._is_audio_file(event.src_path):
            logger.debug(f"Audio file modified: {event.src_path}")
            # Could re-scan metadata here if needed
            pass
    
    def on_moved(self, event):
        """Handle file move/rename events."""
        if event.is_directory:
            return
        
        if self._is_audio_file(event.src_path) or self._is_audio_file(event.dest_path):
            logger.info(f"Audio file moved: {event.src_path} -> {event.dest_path}")
            asyncio.run_coroutine_threadsafe(
                self.callback_manager._handle_file_moved(event.src_path, event.dest_path),
                self.callback_manager._loop
            )


class FileSystemWatcher:
    """
    Multi-threaded filesystem watcher for music library directories.
    
    Monitors configured paths and automatically updates the database
    when audio files are added, removed, or modified.
    """
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.tag_parser = TagParser()
        
        self._observer: Optional[Observer] = None
        self._watched_paths: Set[str] = set()
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._running = False
        
        # Event callbacks
        self._on_library_changed_callbacks: List[Callable] = []
    
    async def start(self):
        """Start the filesystem watcher."""
        if Observer is None:
            logger.warning("watchdog not available, filesystem watching disabled")
            return False
        
        if self._running:
            logger.warning("Filesystem watcher already running")
            return True
        
        try:
            self._loop = asyncio.get_event_loop()
            self._observer = Observer()
            
            handler = AudioFileHandler(self)
            self._observer.schedule(handler, str(Path.home()), recursive=True)
            
            # Watch common music directories
            common_paths = [
                Path.home() / "Music",
                Path.home() / "Downloads",
            ]
            
            for path in common_paths:
                if path.exists():
                    self._observer.schedule(handler, str(path), recursive=True)
                    self._watched_paths.add(str(path))
                    logger.info(f"Watching directory: {path}")
            
            self._observer.start()
            self._running = True
            logger.info("Filesystem watcher started")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start filesystem watcher: {e}")
            return False
    
    async def stop(self):
        """Stop the filesystem watcher."""
        if not self._running:
            return
        
        try:
            self._observer.stop()
            self._observer.join(timeout=5)
            self._running = False
            self._watched_paths.clear()
            logger.info("Filesystem watcher stopped")
        except Exception as e:
            logger.error(f"Error stopping filesystem watcher: {e}")
    
    def add_watch_path(self, path: str, recursive: bool = True):
        """Add a directory to watch."""
        if not self._observer or not self._running:
            logger.warning("Filesystem watcher not running")
            return False
        
        path_obj = Path(path)
        if not path_obj.exists():
            logger.warning(f"Path does not exist: {path}")
            return False
        
        try:
            handler = AudioFileHandler(self)
            self._observer.schedule(handler, str(path_obj), recursive=recursive)
            self._watched_paths.add(str(path_obj))
            logger.info(f"Added watch path: {path_obj}")
            return True
        except Exception as e:
            logger.error(f"Failed to add watch path: {e}")
            return False
    
    def remove_watch_path(self, path: str):
        """Remove a directory from watching."""
        if not self._observer:
            return
        
        path_str = str(Path(path))
        if path_str in self._watched_paths:
            # Note: watchdog doesn't support unscheduling individual paths
            # Would need to restart observer without that path
            self._watched_paths.remove(path_str)
            logger.info(f"Removed watch path (will take effect on restart): {path}")
    
    def get_watched_paths(self) -> List[str]:
        """Get list of currently watched paths."""
        return list(self._watched_paths)
    
    async def _handle_file_added(self, file_path: str):
        """Handle new audio file being added."""
        # Wait briefly to ensure file is fully written
        await asyncio.sleep(0.5)
        
        if not os.path.exists(file_path):
            return
        
        # Check if already in database
        existing = await self.db_manager.get_track_by_path(file_path)
        if existing:
            logger.debug(f"File already in database: {file_path}")
            return
        
        # Parse metadata
        metadata = self.tag_parser.parse_file(file_path)
        if not metadata:
            logger.warning(f"Could not parse metadata: {file_path}")
            return
        
        # Get or create artist
        artist_id = await self.db_manager.get_or_create_artist(metadata['artist'])
        
        # Get or create album
        album_id = await self.db_manager.get_or_create_album(
            metadata['album'],
            artist_id,
            metadata.get('year'),
            metadata.get('genre')
        )
        
        # Create track record
        track = Track(
            file_path=file_path,
            track_title=metadata['track_title'],
            album_id=album_id,
            artist_id=artist_id,
            track_number=metadata['track_number'],
            disc_number=metadata['disc_number'],
            duration_seconds=metadata['duration_ms'] // 1000,
            bitrate_kbps=metadata['bitrate_kbps'],
            sample_rate_hz=metadata['sample_rate_hz'],
            file_extension=Path(file_path).suffix.lower(),
        )
        
        # Add to database
        track_id = await self.db_manager.add_track(track)
        if track_id:
            logger.info(f"Added track to library: {metadata['track_title']}")
            
            # Cache artwork
            cached_artwork = self.tag_parser.cache_artwork(file_path)
            if cached_artwork:
                # Update album with artwork path
                album = await self.db_manager.get_album(album_id)
                if album:
                    album.cached_artwork_path = cached_artwork
                    await self.db_manager.update_artist(type('Artist', (), {
                        'artist_id': artist_id,
                        'cached_avatar_path': cached_artwork
                    })())
            
            self._notify_library_changed()
    
    async def _handle_file_removed(self, file_path: str):
        """Handle audio file being removed."""
        # Remove from database
        await self.db_manager.remove_track_by_path(file_path)
        logger.info(f"Removed track from library: {file_path}")
        self._notify_library_changed()
    
    async def _handle_file_moved(self, old_path: str, new_path: str):
        """Handle audio file being moved/renamed."""
        # Check if old path exists in database
        track = await self.db_manager.get_track_by_path(old_path)
        
        if track:
            # Update file path
            track.file_path = new_path
            await self.db_manager.add_track(track)
            logger.info(f"Updated track path: {old_path} -> {new_path}")
            self._notify_library_changed()
        else:
            # Treat as new file
            await self._handle_file_added(new_path)
    
    def on_library_changed(self, callback: Callable):
        """Register callback for library changes."""
        self._on_library_changed_callbacks.append(callback)
    
    def _notify_library_changed(self):
        """Notify all callbacks of library changes."""
        for callback in self._on_library_changed_callbacks:
            try:
                callback()
            except Exception as e:
                logger.error(f"Error in library changed callback: {e}")
    
    async def scan_directory(self, directory: str) -> int:
        """
        Manually scan a directory for audio files.
        
        Args:
            directory: Path to scan
            
        Returns:
            Number of tracks found/added
        """
        if not os.path.isdir(directory):
            logger.error(f"Invalid directory: {directory}")
            return 0
        
        count = 0
        audio_extensions = AudioFileHandler.SUPPORTED_EXTENSIONS
        
        for root, dirs, files in os.walk(directory):
            for file in files:
                if Path(file).suffix.lower() in audio_extensions:
                    file_path = os.path.join(root, file)
                    
                    # Check if already exists
                    existing = await self.db_manager.get_track_by_path(file_path)
                    if not existing:
                        await self._handle_file_added(file_path)
                        count += 1
        
        logger.info(f"Scanned {directory}: found {count} new tracks")
        return count
