"""
Database Module - Phase 2: Async Local Storage Layer

Provides:
- SQLite database with async connectivity
- Complete relational schema implementation
- Metadata extraction and tag parsing
- Filesystem watcher for automatic library updates
- Artwork caching optimization
"""

from .manager import DatabaseManager
from .schema import SchemaManager
from .tag_parser import TagParser
from .filesystem_watcher import FileSystemWatcher
from .models import Track, Album, Artist, Playlist

__all__ = [
    'DatabaseManager',
    'SchemaManager',
    'TagParser',
    'FileSystemWatcher',
    'Track',
    'Album',
    'Artist',
    'Playlist',
]
