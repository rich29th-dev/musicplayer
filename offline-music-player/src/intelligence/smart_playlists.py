"""
Smart Playlist Engine - Boolean Logic Rules Engine
"""

from typing import List
import logging

logger = logging.getLogger(__name__)


class SmartPlaylistEngine:
    """Evaluates smart playlist rules."""
    
    OPERATORS = {
        'EQUALS': lambda a, b: str(a).lower() == str(b).lower(),
        'NOT_EQUALS': lambda a, b: str(a).lower() != str(b).lower(),
        'CONTAINS': lambda a, b: str(b).lower() in str(a).lower(),
        'GREATER_THAN': lambda a, b: float(a) > float(b),
        'LESS_THAN': lambda a, b: float(a) < float(b),
    }
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
    
    async def evaluate_rules(self, playlist_id: int) -> List[int]:
        """Evaluate smart playlist rules and return matching track IDs."""
        rules = await self.db_manager.get_smart_playlist_rules(playlist_id)
        
        if not rules:
            return []
        
        all_tracks = await self.db_manager.get_all_tracks()
        matching = []
        
        for track in all_tracks:
            if self._track_matches_rules(track, rules):
                matching.append(track.track_id)
        
        return matching
    
    def _track_matches_rules(self, track, rules) -> bool:
        """Check if track matches all rules (AND logic)."""
        for rule in rules:
            if not self._evaluate_rule(track, rule):
                return False
        return True
    
    def _evaluate_rule(self, track, rule) -> bool:
        """Evaluate a single rule against a track."""
        value = getattr(track, rule.target_column, None)
        
        if value is None:
            return False
        
        operator_fn = self.OPERATORS.get(rule.operator_type)
        if not operator_fn:
            return False
        
        try:
            return operator_fn(value, rule.evaluation_value)
        except Exception:
            return False
