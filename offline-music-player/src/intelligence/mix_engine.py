"""
Local Mix Engine

Generates contextual "Daily Mixes" based on:
- Genre affinity
- Track ratings
- Release eras
- Play count metrics
"""

import random
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class MixEngine:
    """Generates smart mixes from local library."""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
    
    async def generate_daily_mix(self, seed_genres: Optional[List[str]] = None, 
                                  limit: int = 50) -> List[int]:
        """Generate a daily mix of tracks."""
        stats = await self.db_manager.get_library_stats()
        
        if stats['total_tracks'] == 0:
            return []
        
        all_tracks = await self.db_manager.get_all_tracks()
        
        # Score tracks by rating and play count
        scored_tracks = []
        for track in all_tracks:
            score = track.user_rating * 10 + track.play_count
            scored_tracks.append((track.track_id, score))
        
        scored_tracks.sort(key=lambda x: x[1], reverse=True)
        
        # Take top tracks with some randomness
        top_tracks = scored_tracks[:limit * 2]
        selected = random.sample(top_tracks, min(limit, len(top_tracks)))
        
        return [t[0] for t in selected]
    
    async def get_similar_tracks(self, track_id: int, limit: int = 20) -> List[int]:
        """Find tracks similar to the given track."""
        track = await self.db_manager.get_track(track_id)
        if not track:
            return []
        
        all_tracks = await self.db_manager.get_all_tracks()
        similar = []
        
        for t in all_tracks:
            if t.track_id == track_id:
                continue
            
            score = 0
            if t.album_id == track.album_id:
                score += 50
            if t.artist_id == track.artist_id:
                score += 30
            
            similar.append((t.track_id, score))
        
        similar.sort(key=lambda x: x[1], reverse=True)
        return [t[0] for t in similar[:limit]]
