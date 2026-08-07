"""
Database Models

Dataclasses representing database entities with serialization support.
"""

from dataclasses import dataclass, field
from typing import Optional, List
from pathlib import Path


@dataclass
class Artist:
    """Artist entity."""
    artist_id: Optional[int] = None
    artist_name: str = ""
    biography_summary: Optional[str] = None
    cached_avatar_path: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            'artist_id': self.artist_id,
            'artist_name': self.artist_name,
            'biography_summary': self.biography_summary,
            'cached_avatar_path': self.cached_avatar_path,
        }


@dataclass
class Album:
    """Album entity."""
    album_id: Optional[int] = None
    album_title: str = ""
    artist_id: int = 0
    release_year: Optional[int] = None
    genre_classification: Optional[str] = None
    cached_artwork_path: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            'album_id': self.album_id,
            'album_title': self.album_title,
            'artist_id': self.artist_id,
            'release_year': self.release_year,
            'genre_classification': self.genre_classification,
            'cached_artwork_path': self.cached_artwork_path,
        }


@dataclass
class Track:
    """Track entity with full metadata."""
    track_id: Optional[int] = None
    file_path: str = ""
    track_title: str = ""
    album_id: int = 0
    artist_id: int = 0
    track_number: int = 0
    disc_number: int = 1
    duration_seconds: int = 0
    bitrate_kbps: int = 0
    sample_rate_hz: int = 44100
    file_extension: str = ""
    play_count: int = 0
    skip_count: int = 0
    user_rating: int = 0  # 0-5
    date_added_timestamp: int = 0
    last_played_timestamp: Optional[int] = None
    
    def to_dict(self) -> dict:
        return {
            'track_id': self.track_id,
            'file_path': self.file_path,
            'track_title': self.track_title,
            'album_id': self.album_id,
            'artist_id': self.artist_id,
            'track_number': self.track_number,
            'disc_number': self.disc_number,
            'duration_seconds': self.duration_seconds,
            'bitrate_kbps': self.bitrate_kbps,
            'sample_rate_hz': self.sample_rate_hz,
            'file_extension': self.file_extension,
            'play_count': self.play_count,
            'skip_count': self.skip_count,
            'user_rating': self.user_rating,
            'date_added_timestamp': self.date_added_timestamp,
            'last_played_timestamp': self.last_played_timestamp,
        }
    
    @property
    def duration_formatted(self) -> str:
        """Get duration as MM:SS string."""
        minutes = self.duration_seconds // 60
        seconds = self.duration_seconds % 60
        return f"{minutes}:{seconds:02d}"
    
    @property
    def filename(self) -> str:
        """Get filename without path."""
        return Path(self.file_path).name


@dataclass
class Playlist:
    """Playlist entity."""
    playlist_id: Optional[int] = None
    playlist_name: str = ""
    description_text: Optional[str] = None
    created_timestamp: int = 0
    
    def to_dict(self) -> dict:
        return {
            'playlist_id': self.playlist_id,
            'playlist_name': self.playlist_name,
            'description_text': self.description_text,
            'created_timestamp': self.created_timestamp,
        }


@dataclass
class PlaylistTrack:
    """Junction entity for playlist-track relationships."""
    playlist_id: int = 0
    track_id: int = 0
    sort_order_index: int = 0
    
    def to_dict(self) -> dict:
        return {
            'playlist_id': self.playlist_id,
            'track_id': self.track_id,
            'sort_order_index': self.sort_order_index,
        }


@dataclass
class SmartPlaylistRule:
    """Smart playlist rule entity."""
    rule_id: Optional[int] = None
    playlist_id: int = 0
    target_column: str = ""
    operator_type: str = ""
    evaluation_value: str = ""
    
    def to_dict(self) -> dict:
        return {
            'rule_id': self.rule_id,
            'playlist_id': self.playlist_id,
            'target_column': self.target_column,
            'operator_type': self.operator_type,
            'evaluation_value': self.evaluation_value,
        }
