"""UI Components"""

import logging
from typing import List, Callable, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class NavItem:
    """Navigation menu item."""
    id: str
    label: str
    icon: str
    route: str


class NavigationPanel:
    """Left sidebar navigation panel."""
    
    DEFAULT_ITEMS = [
        NavItem('home', 'Home', '🏠', '/home'),
        NavItem('tracks', 'Tracks', '🎵', '/tracks'),
        NavItem('albums', 'Albums', '💿', '/albums'),
        NavItem('artists', 'Artists', '👤', '/artists'),
        NavItem('folders', 'Folders', '📁', '/folders'),
    ]
    
    def __init__(self, on_navigate: Callable[[str], None]):
        self.on_navigate = on_navigate
        self.items = self.DEFAULT_ITEMS.copy()
        self.playlists: List[NavItem] = []
    
    def add_playlist(self, playlist_id: int, name: str):
        """Add playlist to navigation."""
        self.playlists.append(NavItem(f'playlist_{playlist_id}', name, '♫', f'/playlist/{playlist_id}'))


class TrackList:
    """Multi-column track list view."""
    
    COLUMNS = ['#', 'Title', 'Artist', 'Album', 'Duration', 'Plays', 'Rating']
    
    def __init__(self, on_track_selected: Callable[[int], None]):
        self.on_track_selected = on_track_selected
        self.tracks = []
        self.sort_column = 'Title'
        self.sort_ascending = True
    
    def set_tracks(self, tracks: List[Any]):
        """Set track data."""
        self.tracks = tracks


class AlbumGrid:
    """Responsive album cover grid."""
    
    def __init__(self, on_album_selected: Callable[[int], None]):
        self.on_album_selected = on_album_selected
        self.albums = []


class PlayerControls:
    """Bottom playback control bar."""
    
    def __init__(self, audio_engine):
        self.audio_engine = audio_engine
    
    def toggle_play_pause(self):
        """Toggle playback state."""
        if self.audio_engine.state.is_playing():
            self.audio_engine.pause()
        elif self.audio_engine.state.is_paused():
            self.audio_engine.resume()
    
    def next_track(self):
        """Skip to next track."""
        self.audio_engine.next_track()
    
    def previous_track(self):
        """Go to previous track."""
        self.audio_engine.previous_track()
    
    def seek(self, position_ms: int):
        """Seek to position."""
        self.audio_engine.seek(position_ms)
    
    def set_volume(self, volume: float):
        """Set volume level."""
        self.audio_engine.set_volume(volume)
