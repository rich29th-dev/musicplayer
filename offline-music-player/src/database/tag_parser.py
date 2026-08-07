"""
Tag Parser Module

Extracts and modifies embedded metadata from audio files:
- ID3v1/v2 tags (MP3)
- Vorbis Comments (FLAC, OGG)
- MP4 Atoms (M4A, AAC)
- Embedded artwork extraction and caching
"""

import os
import hashlib
from pathlib import Path
from typing import Optional, Dict, Any, Tuple
from PIL import Image
import io
import logging

try:
    from mutagen import File as MutagenFile
    from mutagen.id3 import ID3, APIC
except ImportError:
    MutagenFile = None
    ID3 = None
    APIC = None

logger = logging.getLogger(__name__)


class TagParser:
    """
    Native metadata parsing utility for audio files.
    
    Supports reading and modifying:
    - Track name, artist, album, genre
    - Track index, disc number, year
    - Embedded artwork
    """
    
    def __init__(self, cache_dir: Optional[str] = None):
        if cache_dir is None:
            self.cache_dir = Path.home() / ".offline_music_player" / "artwork_cache"
        else:
            self.cache_dir = Path(cache_dir)
        
        # Ensure cache directory exists
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """
        Parse all metadata from an audio file.
        
        Args:
            file_path: Absolute path to audio file
            
        Returns:
            Dictionary containing all metadata fields
        """
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return {}
        
        if MutagenFile is None:
            logger.error("mutagen not available")
            return {}
        
        try:
            audio = MutagenFile(file_path, easy=True)
            if audio is None:
                audio = {}
            
            metadata = {
                'file_path': file_path,
                'track_title': self._extract_tag(audio, 'title', Path(file_path).stem),
                'artist': self._extract_tag(audio, 'artist', 'Unknown Artist'),
                'album': self._extract_tag(audio, 'album', 'Unknown Album'),
                'genre': self._extract_tag(audio, 'genre', 'Unknown'),
                'track_number': self._extract_int(audio, 'tracknumber', 0),
                'disc_number': self._extract_int(audio, 'discnumber', 1),
                'year': self._extract_year(audio),
                'duration_ms': self._extract_duration(audio),
                'bitrate_kbps': self._extract_bitrate(audio),
                'sample_rate_hz': self._extract_sample_rate(audio),
                'has_artwork': self._check_artwork(audio, file_path),
            }
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error parsing tags from {file_path}: {e}")
            return {
                'file_path': file_path,
                'track_title': Path(file_path).stem,
                'artist': 'Unknown Artist',
                'album': 'Unknown Album',
                'genre': 'Unknown',
                'track_number': 0,
                'disc_number': 1,
                'year': None,
                'duration_ms': 0,
                'bitrate_kbps': 0,
                'sample_rate_hz': 44100,
                'has_artwork': False,
            }
    
    def _extract_tag(self, audio: Any, key: str, default: str) -> str:
        """Safely extract a string tag."""
        try:
            if isinstance(audio, dict):
                value = audio.get(key, default)
            elif hasattr(audio, 'get'):
                value = audio.get(key, default)
            else:
                return default
            
            if value is None:
                return default
            
            if isinstance(value, list) and len(value) > 0:
                return str(value[0])
            
            return str(value) if value else default
        except Exception:
            return default
    
    def _extract_int(self, audio: Any, key: str, default: int) -> int:
        """Safely extract an integer tag."""
        try:
            value = self._extract_tag(audio, key, str(default))
            # Handle "3/12" format (track 3 of 12)
            if '/' in value:
                value = value.split('/')[0]
            return int(value)
        except Exception:
            return default
    
    def _extract_year(self, audio: Any) -> Optional[int]:
        """Extract year from date tag."""
        try:
            date_str = self._extract_tag(audio, 'date', '')
            if not date_str:
                date_str = self._extract_tag(audio, 'year', '')
            
            if date_str:
                # Handle "2023-01-01" or "2023" format
                return int(str(date_str)[:4])
        except Exception:
            pass
        return None
    
    def _extract_duration(self, audio: Any) -> int:
        """Extract duration in milliseconds."""
        try:
            if hasattr(audio, 'info') and hasattr(audio.info, 'length'):
                return int(audio.info.length * 1000)
        except Exception:
            pass
        return 0
    
    def _extract_bitrate(self, audio: Any) -> int:
        """Extract bitrate in kbps."""
        try:
            if hasattr(audio, 'info') and hasattr(audio.info, 'bitrate'):
                return int(audio.info.bitrate / 1000)
        except Exception:
            pass
        return 0
    
    def _extract_sample_rate(self, audio: Any) -> int:
        """Extract sample rate in Hz."""
        try:
            if hasattr(audio, 'info') and hasattr(audio.info, 'sample_rate'):
                return audio.info.sample_rate
        except Exception:
            pass
        return 44100
    
    def _check_artwork(self, audio: Any, file_path: str) -> bool:
        """Check if file has embedded artwork."""
        try:
            ext = Path(file_path).suffix.lower()
            
            if ext == '.mp3' and hasattr(audio, 'tags'):
                if audio.tags:
                    return any(key.startswith('APIC:') for key in audio.tags.keys())
            elif ext == '.flac' and hasattr(audio, 'pictures'):
                return len(audio.pictures) > 0 if audio.pictures else False
            elif ext in ['.m4a', '.mp4'] and hasattr(audio, 'tags'):
                if audio.tags:
                    return 'covr' in audio.tags
            
            return False
        except Exception:
            return False
    
    def extract_artwork(self, file_path: str) -> Optional[bytes]:
        """
        Extract embedded artwork bytes from audio file.
        
        Returns:
            Image data (JPEG/PNG) or None
        """
        if MutagenFile is None:
            return None
        
        try:
            audio = MutagenFile(file_path)
            if audio is None:
                return None
            
            ext = Path(file_path).suffix.lower()
            
            # MP3 ID3v2 APIC frames
            if ext == '.mp3' and hasattr(audio, 'tags') and audio.tags:
                for tag in audio.tags.values():
                    if hasattr(tag, 'mime') and 'image' in str(tag.mime):
                        return tag.data
            
            # FLAC pictures
            elif ext == '.flac' and hasattr(audio, 'pictures') and audio.pictures:
                return audio.pictures[0].data
            
            # MP4/M4A covr atoms
            elif ext in ['.m4a', '.mp4'] and hasattr(audio, 'tags'):
                covr = audio.tags.get('covr')
                if covr:
                    return bytes(covr[0])
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting artwork: {e}")
            return None
    
    def cache_artwork(self, file_path: str, max_size: Tuple[int, int] = (500, 500)) -> Optional[str]:
        """
        Extract, downscale, and cache artwork image.
        
        Args:
            file_path: Path to audio file
            max_size: Maximum dimensions (width, height)
            
        Returns:
            Path to cached image file or None
        """
        # Generate cache key from file path hash
        path_hash = hashlib.md5(file_path.encode()).hexdigest()
        cache_path = self.cache_dir / f"{path_hash}.jpg"
        
        # Return cached version if exists
        if cache_path.exists():
            return str(cache_path)
        
        # Extract artwork
        artwork_data = self.extract_artwork(file_path)
        if not artwork_data:
            return None
        
        try:
            # Load and process image
            img = Image.open(io.BytesIO(artwork_data))
            
            # Convert to RGB if necessary (for PNG with transparency)
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')
            
            # Downscale if needed
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Save as JPEG
            img.save(cache_path, 'JPEG', quality=85, optimize=True)
            
            logger.debug(f"Cached artwork: {cache_path}")
            return str(cache_path)
            
        except Exception as e:
            logger.error(f"Error caching artwork: {e}")
            return None
    
    def get_cached_artwork_path(self, file_path: str) -> Optional[str]:
        """Get path to cached artwork if it exists."""
        path_hash = hashlib.md5(file_path.encode()).hexdigest()
        cache_path = self.cache_dir / f"{path_hash}.jpg"
        
        if cache_path.exists():
            return str(cache_path)
        return None
    
    def update_tags(self, file_path: str, metadata: Dict[str, Any]) -> bool:
        """
        Update embedded tags in audio file.
        
        Args:
            file_path: Path to audio file
            metadata: Dictionary of tag values to update
            
        Returns:
            True if successful
        """
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return False
        
        try:
            ext = Path(file_path).suffix.lower()
            
            if ext == '.mp3':
                return self._update_mp3_tags(file_path, metadata)
            elif ext == '.flac':
                return self._update_flac_tags(file_path, metadata)
            elif ext in ['.m4a', '.mp4']:
                return self._update_mp4_tags(file_path, metadata)
            else:
                logger.warning(f"Tag writing not supported for {ext}")
                return False
                
        except Exception as e:
            logger.error(f"Error updating tags: {e}")
            return False
    
    def _update_mp3_tags(self, file_path: str, metadata: Dict[str, Any]) -> bool:
        """Update MP3 ID3 tags."""
        if ID3 is None:
            return False
        
        try:
            audio = ID3(file_path)
        except Exception:
            audio = ID3()
        
        # Update common tags
        if 'track_title' in metadata:
            from mutagen.id3 import TIT2
            audio['TIT2'] = TIT2(encoding=3, text=metadata['track_title'])
        
        if 'artist' in metadata:
            from mutagen.id3 import TPE1
            audio['TPE1'] = TPE1(encoding=3, text=metadata['artist'])
        
        if 'album' in metadata:
            from mutagen.id3 import TALB
            audio['TALB'] = TALB(encoding=3, text=metadata['album'])
        
        if 'genre' in metadata:
            from mutagen.id3 import TCON
            audio['TCON'] = TCON(encoding=3, text=metadata['genre'])
        
        if 'track_number' in metadata:
            from mutagen.id3 import TRCK
            audio['TRCK'] = TRCK(encoding=3, text=str(metadata['track_number']))
        
        if 'year' in metadata:
            from mutagen.id3 import TDRC
            audio['TDRC'] = TDRC(encoding=3, text=str(metadata['year']))
        
        audio.save(file_path)
        return True
    
    def _update_flac_tags(self, file_path: str, metadata: Dict[str, Any]) -> bool:
        """Update FLAC Vorbis comments."""
        try:
            from mutagen.flac import FLAC
            audio = FLAC(file_path)
            
            if 'track_title' in metadata:
                audio['title'] = metadata['track_title']
            if 'artist' in metadata:
                audio['artist'] = metadata['artist']
            if 'album' in metadata:
                audio['album'] = metadata['album']
            if 'genre' in metadata:
                audio['genre'] = metadata['genre']
            if 'track_number' in metadata:
                audio['tracknumber'] = str(metadata['track_number'])
            if 'year' in metadata:
                audio['date'] = str(metadata['year'])
            
            audio.save()
            return True
            
        except Exception as e:
            logger.error(f"Error updating FLAC tags: {e}")
            return False
    
    def _update_mp4_tags(self, file_path: str, metadata: Dict[str, Any]) -> bool:
        """Update MP4/M4A atom tags."""
        try:
            from mutagen.mp4 import MP4, MP4Tags
            audio = MP4(file_path)
            
            if 'track_title' in metadata:
                audio['\xa9nam'] = metadata['track_title']
            if 'artist' in metadata:
                audio['\xa9ART'] = metadata['artist']
            if 'album' in metadata:
                audio['\xa9alb'] = metadata['album']
            if 'genre' in metadata:
                audio['\xa9gen'] = metadata['genre']
            if 'track_number' in metadata:
                audio['trkn'] = [(metadata['track_number'], 0)]
            if 'year' in metadata:
                audio['\xa9day'] = str(metadata['year'])
            
            audio.save()
            return True
            
        except Exception as e:
            logger.error(f"Error updating MP4 tags: {e}")
            return False
    
    def clear_cache(self):
        """Clear all cached artwork."""
        try:
            for f in self.cache_dir.glob('*.jpg'):
                f.unlink()
            logger.info("Artwork cache cleared")
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
