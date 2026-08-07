"""
Database Manager - Phase 2: Async Local Storage Layer

Provides async SQLite connectivity with:
- Connection pooling
- Thread-safe operations
- CRUD operations for all entities
- Library scanning and indexing
- Smart playlist evaluation
"""

import asyncio
import aiosqlite
from pathlib import Path
from typing import Optional, List, Dict, Any
import logging
from datetime import datetime

from .schema import SchemaManager
from .models import Track, Album, Artist, Playlist
from .tag_parser import TagParser

logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Async database manager for music library.
    
    Handles all database operations with connection pooling
    and thread-safe async access patterns.
    """

    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            self.db_path = Path.home() / ".offline_music_player" / "music_library.db"
        else:
            self.db_path = Path(db_path)

        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self._db: Optional[aiosqlite.Connection] = None
        self._schema_manager = SchemaManager()
        self._tag_parser = TagParser()
        self._lock = asyncio.Lock()
        self._initialized = False

    async def initialize(self):
        """Initialize database connection and schema."""
        logger.info(f"Initializing database at {self.db_path}")
        
        async with self._lock:
            if self._initialized:
                return

            try:
                # Create connection
                self._db = await aiosqlite.connect(str(self.db_path))
                self._db.row_factory = aiosqlite.Row
                
                # Enable foreign keys
                await self._db.execute("PRAGMA foreign_keys = ON")
                
                # Create schema
                await self._schema_manager.create_schema(self._db)
                
                self._initialized = True
                logger.info("Database initialized successfully")
                
            except Exception as e:
                logger.error(f"Failed to initialize database: {e}")
                raise

    async def close(self):
        """Close database connection."""
        if self._db:
            await self._db.close()
            self._initialized = False
            logger.info("Database connection closed")

    # ==================== ARTIST OPERATIONS ====================

    async def get_or_create_artist(self, artist_name: str) -> int:
        """Get existing artist ID or create new artist."""
        async with self._lock:
            # Try to find existing artist
            cursor = await self._db.execute(
                "SELECT artist_id FROM artists WHERE artist_name = ?",
                (artist_name,)
            )
            row = await cursor.fetchone()
            
            if row:
                return row['artist_id']
            
            # Create new artist
            cursor = await self._db.execute(
                "INSERT INTO artists (artist_name) VALUES (?)",
                (artist_name,)
            )
            await self._db.commit()
            return cursor.lastrowid

    async def get_artist(self, artist_id: int) -> Optional[Artist]:
        """Get artist by ID."""
        async with self._lock:
            cursor = await self._db.execute(
                "SELECT * FROM artists WHERE artist_id = ?",
                (artist_id,)
            )
            row = await cursor.fetchone()
            
            if row:
                return Artist(
                    artist_id=row['artist_id'],
                    artist_name=row['artist_name'],
                    biography_summary=row['biography_summary'],
                    cached_avatar_path=row['cached_avatar_path']
                )
            return None

    async def get_all_artists(self) -> List[Artist]:
        """Get all artists."""
        async with self._lock:
            cursor = await self._db.execute(
                "SELECT * FROM artists ORDER BY artist_name"
            )
            rows = await cursor.fetchall()
            
            return [
                Artist(
                    artist_id=row['artist_id'],
                    artist_name=row['artist_name'],
                    biography_summary=row['biography_summary'],
                    cached_avatar_path=row['cached_avatar_path']
                )
                for row in rows
            ]

    # ==================== ALBUM OPERATIONS ====================

    async def get_or_create_album(self, album_title: str, artist_id: int, 
                                   release_year: Optional[int] = None,
                                   genre: Optional[str] = None) -> int:
        """Get existing album ID or create new album."""
        async with self._lock:
            cursor = await self._db.execute(
                "SELECT album_id FROM albums WHERE album_title = ? AND artist_id = ?",
                (album_title, artist_id)
            )
            row = await cursor.fetchone()
            
            if row:
                return row['album_id']
            
            cursor = await self._db.execute(
                """INSERT INTO albums (album_title, artist_id, release_year, genre_classification) 
                   VALUES (?, ?, ?, ?)""",
                (album_title, artist_id, release_year, genre)
            )
            await self._db.commit()
            return cursor.lastrowid

    async def get_album(self, album_id: int) -> Optional[Album]:
        """Get album by ID."""
        async with self._lock:
            cursor = await self._db.execute(
                """SELECT a.*, ar.artist_name 
                   FROM albums a 
                   JOIN artists ar ON a.artist_id = ar.artist_id 
                   WHERE a.album_id = ?""",
                (album_id,)
            )
            row = await cursor.fetchone()
            
            if row:
                return Album(
                    album_id=row['album_id'],
                    album_title=row['album_title'],
                    artist_id=row['artist_id'],
                    artist_name=row['artist_name'],
                    release_year=row['release_year'],
                    genre=row['genre_classification'],
                    cached_artwork_path=row['cached_artwork_path']
                )
            return None

    async def get_all_albums(self) -> List[Album]:
        """Get all albums with artist info."""
        async with self._lock:
            cursor = await self._db.execute(
                """SELECT a.*, ar.artist_name 
                   FROM albums a 
                   JOIN artists ar ON a.artist_id = ar.artist_id 
                   ORDER BY a.album_title"""
            )
            rows = await cursor.fetchall()
            
            return [
                Album(
                    album_id=row['album_id'],
                    album_title=row['album_title'],
                    artist_id=row['artist_id'],
                    artist_name=row['artist_name'],
                    release_year=row['release_year'],
                    genre=row['genre_classification'],
                    cached_artwork_path=row['cached_artwork_path']
                )
                for row in rows
            ]

    # ==================== TRACK OPERATIONS ====================

    async def add_track(self, track: Track) -> int:
        """Add or update a track."""
        async with self._lock:
            cursor = await self._db.execute(
                """INSERT OR REPLACE INTO tracks 
                   (file_path, track_title, album_id, artist_id, track_number, 
                    disc_number, duration_seconds, bitrate_kbps, sample_rate_hz, 
                    file_extension, play_count, skip_count, user_rating)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (track.file_path, track.track_title, track.album_id, track.artist_id,
                 track.track_number, track.disc_number, track.duration_seconds,
                 track.bitrate_kbps, track.sample_rate_hz, track.file_extension,
                 track.play_count, track.skip_count, track.user_rating)
            )
            await self._db.commit()
            return cursor.lastrowid

    async def get_track(self, track_id: int) -> Optional[Track]:
        """Get track by ID."""
        async with self._lock:
            cursor = await self._db.execute(
                """SELECT t.*, a.album_title, ar.artist_name
                   FROM tracks t
                   JOIN albums a ON t.album_id = a.album_id
                   JOIN artists ar ON t.artist_id = ar.artist_id
                   WHERE t.track_id = ?""",
                (track_id,)
            )
            row = await cursor.fetchone()
            
            if row:
                return Track(
                    track_id=row['track_id'],
                    file_path=row['file_path'],
                    track_title=row['track_title'],
                    album_id=row['album_id'],
                    album_title=row['album_title'],
                    artist_id=row['artist_id'],
                    artist_name=row['artist_name'],
                    track_number=row['track_number'],
                    disc_number=row['disc_number'],
                    duration_seconds=row['duration_seconds'],
                    bitrate_kbps=row['bitrate_kbps'],
                    sample_rate_hz=row['sample_rate_hz'],
                    file_extension=row['file_extension'],
                    play_count=row['play_count'],
                    skip_count=row['skip_count'],
                    user_rating=row['user_rating'],
                    date_added=row['date_added_timestamp'],
                    last_played=row['last_played_timestamp']
                )
            return None

    async def get_track_by_path(self, file_path: str) -> Optional[Track]:
        """Get track by file path."""
        async with self._lock:
            cursor = await self._db.execute(
                "SELECT * FROM tracks WHERE file_path = ?",
                (file_path,)
            )
            row = await cursor.fetchone()
            
            if row:
                return Track(
                    track_id=row['track_id'],
                    file_path=row['file_path'],
                    track_title=row['track_title'],
                    album_id=row['album_id'],
                    artist_id=row['artist_id'],
                    track_number=row['track_number'],
                    disc_number=row['disc_number'],
                    duration_seconds=row['duration_seconds'],
                    bitrate_kbps=row['bitrate_kbps'],
                    sample_rate_hz=row['sample_rate_hz'],
                    file_extension=row['file_extension'],
                    play_count=row['play_count'],
                    skip_count=row['skip_count'],
                    user_rating=row['user_rating'],
                    date_added=row['date_added_timestamp'],
                    last_played=row['last_played_timestamp']
                )
            return None

    async def get_all_tracks(self) -> List[Track]:
        """Get all tracks with metadata."""
        async with self._lock:
            cursor = await self._db.execute(
                """SELECT t.*, a.album_title, ar.artist_name
                   FROM tracks t
                   JOIN albums a ON t.album_id = a.album_id
                   JOIN artists ar ON t.artist_id = ar.artist_id
                   ORDER BY ar.artist_name, a.album_title, t.track_number"""
            )
            rows = await cursor.fetchall()
            
            return [
                Track(
                    track_id=row['track_id'],
                    file_path=row['file_path'],
                    track_title=row['track_title'],
                    album_id=row['album_id'],
                    album_title=row['album_title'],
                    artist_id=row['artist_id'],
                    artist_name=row['artist_name'],
                    track_number=row['track_number'],
                    disc_number=row['disc_number'],
                    duration_seconds=row['duration_seconds'],
                    bitrate_kbps=row['bitrate_kbps'],
                    sample_rate_hz=row['sample_rate_hz'],
                    file_extension=row['file_extension'],
                    play_count=row['play_count'],
                    skip_count=row['skip_count'],
                    user_rating=row['user_rating'],
                    date_added=row['date_added_timestamp'],
                    last_played=row['last_played_timestamp']
                )
                for row in rows
            ]

    async def delete_track(self, track_id: int):
        """Delete a track."""
        async with self._lock:
            await self._db.execute(
                "DELETE FROM tracks WHERE track_id = ?",
                (track_id,)
            )
            await self._db.commit()

    async def delete_track_by_path(self, file_path: str):
        """Delete track by file path."""
        async with self._lock:
            await self._db.execute(
                "DELETE FROM tracks WHERE file_path = ?",
                (file_path,)
            )
            await self._db.commit()

    async def update_play_count(self, track_id: int):
        """Increment play count and update last played timestamp."""
        async with self._lock:
            now = int(datetime.now().timestamp())
            await self._db.execute(
                """UPDATE tracks 
                   SET play_count = play_count + 1, last_played_timestamp = ?
                   WHERE track_id = ?""",
                (now, track_id)
            )
            await self._db.commit()

    async def update_skip_count(self, track_id: int):
        """Increment skip count."""
        async with self._lock:
            await self._db.execute(
                "UPDATE tracks SET skip_count = skip_count + 1 WHERE track_id = ?",
                (track_id,)
            )
            await self._db.commit()

    async def update_rating(self, track_id: int, rating: int):
        """Update track rating (0-5)."""
        rating = max(0, min(5, rating))
        async with self._lock:
            await self._db.execute(
                "UPDATE tracks SET user_rating = ? WHERE track_id = ?",
                (rating, track_id)
            )
            await self._db.commit()

    # ==================== LIBRARY SCANNING ====================

    async def scan_directory(self, directory: str) -> Dict[str, Any]:
        """Scan a directory for audio files and add to library."""
        logger.info(f"Scanning directory: {directory}")
        
        stats = {
            'scanned': 0,
            'added': 0,
            'updated': 0,
            'errors': 0
        }
        
        dir_path = Path(directory)
        if not dir_path.exists():
            logger.error(f"Directory does not exist: {directory}")
            return stats

        audio_extensions = {'.mp3', '.m4a', '.aac', '.ogg', '.wma', 
                           '.flac', '.alac', '.wav', '.aiff', '.dsf', '.dff'}
        
        audio_files = [f for f in dir_path.rglob('*') 
                      if f.suffix.lower() in audio_extensions]
        
        for file_path in audio_files:
            stats['scanned'] += 1
            
            try:
                # Check if already in database
                existing = await self.get_track_by_path(str(file_path))
                
                # Parse metadata
                metadata = await asyncio.to_thread(
                    self._tag_parser.parse_file, str(file_path)
                )
                
                if not metadata:
                    stats['errors'] += 1
                    continue
                
                # Get or create artist
                artist_id = await self.get_or_create_artist(metadata.get('artist', 'Unknown'))
                
                # Get or create album
                album_id = await self.get_or_create_album(
                    metadata.get('album', 'Unknown'),
                    artist_id,
                    metadata.get('year'),
                    metadata.get('genre')
                )
                
                # Create track object
                track = Track(
                    track_id=existing.track_id if existing else None,
                    file_path=str(file_path),
                    track_title=metadata.get('title', file_path.stem),
                    album_id=album_id,
                    artist_id=artist_id,
                    track_number=metadata.get('track_number', 0),
                    disc_number=metadata.get('disc_number', 1),
                    duration_seconds=metadata.get('duration', 0),
                    bitrate_kbps=metadata.get('bitrate'),
                    sample_rate_hz=metadata.get('sample_rate'),
                    file_extension=file_path.suffix.lower(),
                    play_count=existing.play_count if existing else 0,
                    skip_count=existing.skip_count if existing else 0,
                    user_rating=existing.user_rating if existing else 0
                )
                
                if existing:
                    await self.add_track(track)
                    stats['updated'] += 1
                else:
                    await self.add_track(track)
                    stats['added'] += 1
                    
            except Exception as e:
                logger.error(f"Error processing {file_path}: {e}")
                stats['errors'] += 1
        
        logger.info(f"Scan complete: {stats}")
        return stats

    async def get_library_stats(self) -> Dict[str, Any]:
        """Get library statistics."""
        async with self._lock:
            cursor = await self._db.execute("SELECT COUNT(*) as count FROM tracks")
            row = await cursor.fetchone()
            total_tracks = row['count'] if row else 0
            
            cursor = await self._db.execute("SELECT COUNT(*) as count FROM albums")
            row = await cursor.fetchone()
            total_albums = row['count'] if row else 0
            
            cursor = await self._db.execute("SELECT COUNT(*) as count FROM artists")
            row = await cursor.fetchone()
            total_artists = row['count'] if row else 0
            
            cursor = await self._db.execute("SELECT SUM(duration_seconds) as total FROM tracks")
            row = await cursor.fetchone()
            total_duration = row['total'] if row else 0
            
            return {
                'total_tracks': total_tracks,
                'total_albums': total_albums,
                'total_artists': total_artists,
                'total_duration_seconds': total_duration
            }

    # ==================== PLAYLIST OPERATIONS ====================

    async def create_playlist(self, name: str, description: Optional[str] = None) -> int:
        """Create a new playlist."""
        async with self._lock:
            cursor = await self._db.execute(
                "INSERT INTO playlists (playlist_name, description_text) VALUES (?, ?)",
                (name, description)
            )
            await self._db.commit()
            return cursor.lastrowid

    async def get_playlist(self, playlist_id: int) -> Optional[Playlist]:
        """Get playlist by ID."""
        async with self._lock:
            cursor = await self._db.execute(
                "SELECT * FROM playlists WHERE playlist_id = ?",
                (playlist_id,)
            )
            row = await cursor.fetchone()
            
            if row:
                return Playlist(
                    playlist_id=row['playlist_id'],
                    playlist_name=row['playlist_name'],
                    description=row['description_text'],
                    created_date=row['created_timestamp']
                )
            return None

    async def get_all_playlists(self) -> List[Playlist]:
        """Get all playlists."""
        async with self._lock:
            cursor = await self._db.execute(
                "SELECT * FROM playlists ORDER BY playlist_name"
            )
            rows = await cursor.fetchall()
            
            return [
                Playlist(
                    playlist_id=row['playlist_id'],
                    playlist_name=row['playlist_name'],
                    description=row['description_text'],
                    created_date=row['created_timestamp']
                )
                for row in rows
            ]

    async def add_track_to_playlist(self, playlist_id: int, track_id: int, 
                                     sort_order: Optional[int] = None):
        """Add track to playlist."""
        async with self._lock:
            # Get current max sort order
            if sort_order is None:
                cursor = await self._db.execute(
                    "SELECT MAX(sort_order_index) as max_order FROM playlist_tracks WHERE playlist_id = ?",
                    (playlist_id,)
                )
                row = await cursor.fetchone()
                sort_order = (row['max_order'] or 0) + 1
            
            await self._db.execute(
                """INSERT OR REPLACE INTO playlist_tracks (playlist_id, track_id, sort_order_index)
                   VALUES (?, ?, ?)""",
                (playlist_id, track_id, sort_order)
            )
            await self._db.commit()

    async def remove_track_from_playlist(self, playlist_id: int, track_id: int):
        """Remove track from playlist."""
        async with self._lock:
            await self._db.execute(
                "DELETE FROM playlist_tracks WHERE playlist_id = ? AND track_id = ?",
                (playlist_id, track_id)
            )
            await self._db.commit()

    async def get_playlist_tracks(self, playlist_id: int) -> List[Track]:
        """Get all tracks in a playlist."""
        async with self._lock:
            cursor = await self._db.execute(
                """SELECT t.*, a.album_title, ar.artist_name
                   FROM tracks t
                   JOIN playlist_tracks pt ON t.track_id = pt.track_id
                   JOIN albums a ON t.album_id = a.album_id
                   JOIN artists ar ON t.artist_id = ar.artist_id
                   WHERE pt.playlist_id = ?
                   ORDER BY pt.sort_order_index""",
                (playlist_id,)
            )
            rows = await cursor.fetchall()
            
            return [
                Track(
                    track_id=row['track_id'],
                    file_path=row['file_path'],
                    track_title=row['track_title'],
                    album_id=row['album_id'],
                    album_title=row['album_title'],
                    artist_id=row['artist_id'],
                    artist_name=row['artist_name'],
                    track_number=row['track_number'],
                    disc_number=row['disc_number'],
                    duration_seconds=row['duration_seconds'],
                    bitrate_kbps=row['bitrate_kbps'],
                    sample_rate_hz=row['sample_rate_hz'],
                    file_extension=row['file_extension'],
                    play_count=row['play_count'],
                    skip_count=row['skip_count'],
                    user_rating=row['user_rating']
                )
                for row in rows
            ]

    async def delete_playlist(self, playlist_id: int):
        """Delete a playlist."""
        async with self._lock:
            await self._db.execute(
                "DELETE FROM playlists WHERE playlist_id = ?",
                (playlist_id,)
            )
            await self._db.commit()

    # ==================== SMART PLAYLIST OPERATIONS ====================

    async def add_smart_playlist_rule(self, playlist_id: int, column: str,
                                       operator: str, value: str):
        """Add a rule to a smart playlist."""
        async with self._lock:
            await self._db.execute(
                """INSERT INTO smart_playlist_rules (playlist_id, target_column, operator_type, evaluation_value)
                   VALUES (?, ?, ?, ?)""",
                (playlist_id, column, operator, value)
            )
            await self._db.commit()

    async def get_smart_playlist_rules(self, playlist_id: int) -> List[Dict[str, Any]]:
        """Get rules for a smart playlist."""
        async with self._lock:
            cursor = await self._db.execute(
                "SELECT * FROM smart_playlist_rules WHERE playlist_id = ?",
                (playlist_id,)
            )
            rows = await cursor.fetchall()
            
            return [
                {
                    'rule_id': row['rule_id'],
                    'playlist_id': row['playlist_id'],
                    'target_column': row['target_column'],
                    'operator': row['operator_type'],
                    'value': row['evaluation_value']
                }
                for row in rows
            ]

    # ==================== SEARCH OPERATIONS ====================

    async def search_tracks(self, query: str, limit: int = 50) -> List[Track]:
        """Search tracks by title, artist, or album."""
        async with self._lock:
            search_pattern = f"%{query}%"
            cursor = await self._db.execute(
                """SELECT t.*, a.album_title, ar.artist_name
                   FROM tracks t
                   JOIN albums a ON t.album_id = a.album_id
                   JOIN artists ar ON t.artist_id = ar.artist_id
                   WHERE t.track_title LIKE ? OR ar.artist_name LIKE ? OR a.album_title LIKE ?
                   LIMIT ?""",
                (search_pattern, search_pattern, search_pattern, limit)
            )
            rows = await cursor.fetchall()
            
            return [
                Track(
                    track_id=row['track_id'],
                    file_path=row['file_path'],
                    track_title=row['track_title'],
                    album_id=row['album_id'],
                    album_title=row['album_title'],
                    artist_id=row['artist_id'],
                    artist_name=row['artist_name'],
                    track_number=row['track_number'],
                    disc_number=row['disc_number'],
                    duration_seconds=row['duration_seconds'],
                    bitrate_kbps=row['bitrate_kbps'],
                    sample_rate_hz=row['sample_rate_hz'],
                    file_extension=row['file_extension'],
                    play_count=row['play_count'],
                    skip_count=row['skip_count'],
                    user_rating=row['user_rating']
                )
                for row in rows
            ]

    async def search_artists(self, query: str, limit: int = 20) -> List[Artist]:
        """Search artists by name."""
        async with self._lock:
            search_pattern = f"%{query}%"
            cursor = await self._db.execute(
                "SELECT * FROM artists WHERE artist_name LIKE ? LIMIT ?",
                (search_pattern, limit)
            )
            rows = await cursor.fetchall()
            
            return [
                Artist(
                    artist_id=row['artist_id'],
                    artist_name=row['artist_name'],
                    biography_summary=row['biography_summary'],
                    cached_avatar_path=row['cached_avatar_path']
                )
                for row in rows
            ]

    async def search_albums(self, query: str, limit: int = 20) -> List[Album]:
        """Search albums by title."""
        async with self._lock:
            search_pattern = f"%{query}%"
            cursor = await self._db.execute(
                """SELECT a.*, ar.artist_name
                   FROM albums a
                   JOIN artists ar ON a.artist_id = ar.artist_id
                   WHERE a.album_title LIKE ? OR ar.artist_name LIKE ?
                   LIMIT ?""",
                (search_pattern, search_pattern, limit)
            )
            rows = await cursor.fetchall()
            
            return [
                Album(
                    album_id=row['album_id'],
                    album_title=row['album_title'],
                    artist_id=row['artist_id'],
                    artist_name=row['artist_name'],
                    release_year=row['release_year'],
                    genre=row['genre_classification'],
                    cached_artwork_path=row['cached_artwork_path']
                )
                for row in rows
            ]
