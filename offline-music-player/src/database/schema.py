"""
Database Schema Manager

Creates and manages SQLite database schema with:
- Relational tables (artists, albums, tracks, playlists)
- Smart playlist rules
- Performance optimization indices
- Foreign key constraints
"""

import sqlite3
from pathlib import Path
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class SchemaManager:
    """Manages database schema creation and migrations."""
    
    SCHEMA_VERSION = 1
    
    # Complete schema as specified in requirements
    SCHEMA_SQL = """
    -- Enables relational cascading and data constraint enforcement
    PRAGMA foreign_keys = ON;
    
    -- Artists Table: Houses unified record files for recording entities
    CREATE TABLE IF NOT EXISTS artists (
        artist_id INTEGER PRIMARY KEY AUTOINCREMENT,
        artist_name TEXT NOT NULL UNIQUE COLLATE NOCASE,
        biography_summary TEXT,
        cached_avatar_path TEXT
    );
    
    -- Albums Table: Groups records belonging to distinct album configurations
    CREATE TABLE IF NOT EXISTS albums (
        album_id INTEGER PRIMARY KEY AUTOINCREMENT,
        album_title TEXT NOT NULL COLLATE NOCASE,
        artist_id INTEGER NOT NULL,
        release_year INTEGER,
        genre_classification TEXT,
        cached_artwork_path TEXT,
        FOREIGN KEY (artist_id) REFERENCES artists(artist_id) ON DELETE CASCADE,
        UNIQUE(album_title, artist_id)
    );
    
    -- Tracks Table: Primary indexing registry for absolute local system pathways and metrics
    CREATE TABLE IF NOT EXISTS tracks (
        track_id INTEGER PRIMARY KEY AUTOINCREMENT,
        file_path TEXT NOT NULL UNIQUE,
        track_title TEXT NOT NULL COLLATE NOCASE,
        album_id INTEGER NOT NULL,
        artist_id INTEGER NOT NULL,
        track_number INTEGER DEFAULT 0,
        disc_number INTEGER DEFAULT 1,
        duration_seconds INTEGER NOT NULL,
        bitrate_kbps INTEGER,
        sample_rate_hz INTEGER,
        file_extension TEXT,
        play_count INTEGER DEFAULT 0,
        skip_count INTEGER DEFAULT 0,
        user_rating INTEGER DEFAULT 0 CHECK (user_rating BETWEEN 0 AND 5),
        date_added_timestamp INTEGER DEFAULT (strftime('%s', 'now')),
        last_played_timestamp INTEGER,
        FOREIGN KEY (album_id) REFERENCES albums(album_id) ON DELETE CASCADE,
        FOREIGN KEY (artist_id) REFERENCES artists(artist_id) ON DELETE CASCADE
    );
    
    -- Playlists Table: Base identification structure for playlist containers
    CREATE TABLE IF NOT EXISTS playlists (
        playlist_id INTEGER PRIMARY KEY AUTOINCREMENT,
        playlist_name TEXT NOT NULL UNIQUE COLLATE NOCASE,
        description_text TEXT,
        created_timestamp INTEGER DEFAULT (strftime('%s', 'now'))
    );
    
    -- Playlist_Tracks Table: Junction configuration mapping many-to-many relationships
    CREATE TABLE IF NOT EXISTS playlist_tracks (
        playlist_id INTEGER NOT NULL,
        track_id INTEGER NOT NULL,
        sort_order_index INTEGER NOT NULL,
        PRIMARY KEY (playlist_id, track_id),
        FOREIGN KEY (playlist_id) REFERENCES playlists(playlist_id) ON DELETE CASCADE,
        FOREIGN KEY (track_id) REFERENCES tracks(track_id) ON DELETE CASCADE
    );
    
    -- Smart_Playlist_Rules Table: Stores parameters for conditional automation queries
    CREATE TABLE IF NOT EXISTS smart_playlist_rules (
        rule_id INTEGER PRIMARY KEY AUTOINCREMENT,
        playlist_id INTEGER NOT NULL,
        target_column TEXT NOT NULL,
        operator_type TEXT NOT NULL,
        evaluation_value TEXT NOT NULL,
        FOREIGN KEY (playlist_id) REFERENCES playlists(playlist_id) ON DELETE CASCADE
    );
    
    -- Performance Optimization Database Indices
    CREATE INDEX IF NOT EXISTS idx_track_search ON tracks (track_title, album_id, artist_id);
    CREATE INDEX IF NOT EXISTS idx_file_path ON tracks (file_path);
    CREATE INDEX IF NOT EXISTS idx_album_lookup ON albums (album_title);
    CREATE INDEX IF NOT EXISTS idx_artist_lookup ON artists (artist_name);
    CREATE INDEX IF NOT EXISTS idx_playlist_tracks ON playlist_tracks (playlist_id, sort_order_index);
    CREATE INDEX IF NOT EXISTS idx_smart_rules ON smart_playlist_rules (playlist_id);
    """
    
    def __init__(self, db_path: Optional[str] = None):
        if db_path:
            self.db_path = Path(db_path)
        else:
            self.db_path = None
        self._connection: Optional[sqlite3.Connection] = None
    
    async def create_schema(self, db_connection):
        """
        Create schema on provided aiosqlite connection.
        
        Args:
            db_connection: aiosqlite.Connection instance
        """
        try:
            # Execute schema
            await db_connection.executescript(self.SCHEMA_SQL)
            await db_connection.commit()
            
            logger.info("Database schema created successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create schema: {e}")
            return False
    
    def initialize(self) -> bool:
        """
        Initialize database with schema.
        
        Returns:
            True if successful
        """
        try:
            # Ensure parent directory exists
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Connect and enable foreign keys
            self._connection = sqlite3.connect(str(self.db_path))
            self._connection.execute("PRAGMA foreign_keys = ON")
            
            # Execute schema
            self._connection.executescript(self.SCHEMA_SQL)
            self._connection.commit()
            
            # Set user version for schema tracking
            self._connection.execute(f"PRAGMA user_version = {self.SCHEMA_VERSION}")
            self._connection.commit()
            
            logger.info(f"Database initialized at {self.db_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            return False
    
    def get_schema_version(self) -> int:
        """Get current schema version."""
        if not self._connection:
            return 0
        
        try:
            cursor = self._connection.execute("PRAGMA user_version")
            return cursor.fetchone()[0]
        except Exception:
            return 0
    
    def needs_migration(self) -> bool:
        """Check if database needs migration."""
        return self.get_schema_version() < self.SCHEMA_VERSION
    
    def migrate(self) -> bool:
        """
        Run database migrations.
        
        Returns:
            True if successful
        """
        current_version = self.get_schema_version()
        
        if current_version >= self.SCHEMA_VERSION:
            logger.info("Database schema is up to date")
            return True
        
        logger.info(f"Migrating database from version {current_version} to {self.SCHEMA_VERSION}")
        
        try:
            # For now, just re-run the full schema
            # In production, would have incremental migration scripts
            self._connection.executescript(self.SCHEMA_SQL)
            self._connection.execute(f"PRAGMA user_version = {self.SCHEMA_VERSION}")
            self._connection.commit()
            
            logger.info("Database migration completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Migration failed: {e}")
            return False
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection."""
        if not self._connection:
            raise RuntimeError("Database not initialized")
        return self._connection
    
    def close(self):
        """Close database connection."""
        if self._connection:
            self._connection.close()
            self._connection = None
            logger.debug("Database connection closed")
