"""
Listening Analytics Module
"""

from typing import Dict, List, Any
from datetime import timedelta
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)


class ListeningAnalytics:
    """Analytics engine for listening habits."""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
    
    async def get_listening_stats(self, days: int = 30) -> Dict[str, Any]:
        """Get listening statistics for time period."""
        all_tracks = await self.db_manager.get_all_tracks()
        
        total_plays = sum(t.play_count for t in all_tracks)
        total_skips = sum(t.skip_count for t in all_tracks)
        
        sorted_by_plays = sorted(all_tracks, key=lambda t: t.play_count, reverse=True)
        top_tracks = sorted_by_plays[:10] if sorted_by_plays else []
        
        return {
            'period_days': days,
            'total_plays': total_plays,
            'total_skips': total_skips,
            'skip_ratio': total_skips / max(total_plays, 1),
            'unique_tracks': len([t for t in all_tracks if t.play_count > 0]),
            'top_tracks': [{'id': t.track_id, 'title': t.track_title, 'plays': t.play_count} 
                          for t in top_tracks],
        }
    
    async def get_genre_distribution(self) -> Dict[str, int]:
        """Get play count distribution by genre."""
        all_albums = await self.db_manager.get_all_albums()
        all_tracks = await self.db_manager.get_all_tracks()
        
        genre_plays = defaultdict(int)
        album_genre = {a.album_id: a.genre_classification or 'Unknown' for a in all_albums}
        
        for track in all_tracks:
            genre = album_genre.get(track.album_id, 'Unknown')
            genre_plays[genre] += track.play_count
        
        return dict(genre_plays)
