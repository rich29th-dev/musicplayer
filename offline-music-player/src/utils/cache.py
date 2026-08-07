"""
Cache Management

Handles artwork and metadata caching.
"""

import os
import hashlib
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class ArtworkCache:
    """Manages cached album artwork."""
    
    def __init__(self, cache_dir: Optional[str] = None):
        if cache_dir is None:
            self.cache_dir = Path.home() / ".offline_music_player" / "artwork_cache"
        else:
            self.cache_dir = Path(cache_dir)
        
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def get_cache_path(self, identifier: str) -> Path:
        """Get cache file path for an identifier."""
        hash_id = hashlib.md5(identifier.encode()).hexdigest()
        return self.cache_dir / f"{hash_id}.jpg"
    
    def has_cached(self, identifier: str) -> bool:
        """Check if artwork is cached."""
        return self.get_cache_path(identifier).exists()
    
    def get_cached(self, identifier: str) -> Optional[Path]:
        """Get cached artwork path if exists."""
        path = self.get_cache_path(identifier)
        return path if path.exists() else None
    
    def store(self, identifier: str, data: bytes):
        """Store artwork in cache."""
        try:
            path = self.get_cache_path(identifier)
            with open(path, 'wb') as f:
                f.write(data)
            logger.debug(f"Cached artwork: {identifier}")
        except Exception as e:
            logger.error(f"Failed to cache artwork: {e}")
    
    def clear(self):
        """Clear all cached artwork."""
        try:
            for f in self.cache_dir.glob('*.jpg'):
                f.unlink()
            logger.info("Artwork cache cleared")
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
    
    def get_size(self) -> int:
        """Get total cache size in bytes."""
        total = 0
        for f in self.cache_dir.glob('*.jpg'):
            total += f.stat().st_size
        return total
