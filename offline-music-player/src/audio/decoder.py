"""
Audio Decoder Module

Handles multi-format audio decoding with support for:
- Lossy formats: MP3, M4A, AAC, OGG, WMA
- Lossless/Uncompressed: FLAC, ALAC, WAV, AIFF, DSD

Uses mutagen for metadata and pydub/ffmpeg for decoding.
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any, BinaryIO
from dataclasses import dataclass
import logging

try:
    from mutagen import File as MutagenFile
    from mutagen.mp3 import MP3
    from mutagen.flac import FLAC
    from mutagen.mp4 import MP4
    from mutagen.oggvorbis import OggVorbis
    from mutagen.wave import WAVE
    from mutagen.aiff import AIFF
except ImportError:
    MutagenFile = None
    logger = logging.getLogger(__name__)
    logger.warning("mutagen not installed. Metadata parsing disabled.")

try:
    from pydub import AudioSegment
except ImportError:
    AudioSegment = None
    logger = logging.getLogger(__name__)
    logger.warning("pydub not installed. Audio decoding disabled.")

logger = logging.getLogger(__name__)


@dataclass
class AudioInfo:
    """Container for audio file information."""
    file_path: str
    track_title: str
    artist: str
    album: str
    genre: str
    track_number: int
    disc_number: int
    duration_ms: int
    bitrate_kbps: int
    sample_rate_hz: int
    file_extension: str
    year: Optional[int] = None
    has_artwork: bool = False
    replaygain_track_gain: Optional[float] = None
    replaygain_album_gain: Optional[float] = None


class AudioDecoder:
    """
    Multi-format audio decoder with metadata extraction.
    
    Supports gapless playback through precise sample-accurate decoding.
    """
    
    # Supported extensions
    SUPPORTED_EXTENSIONS = {
        '.mp3', '.m4a', '.aac', '.ogg', '.wma',
        '.flac', '.alac', '.wav', '.aiff', '.dsf', '.dff'
    }
    
    def __init__(self):
        self._cache: Dict[str, AudioInfo] = {}
    
    @classmethod
    def is_supported(cls, file_path: str) -> bool:
        """Check if file extension is supported."""
        return Path(file_path).suffix.lower() in cls.SUPPORTED_EXTENSIONS
    
    def decode(self, file_path: str, start_ms: int = 0, duration_ms: Optional[int] = None) -> Optional[bytes]:
        """
        Decode audio file to raw PCM bytes.
        
        Args:
            file_path: Absolute path to audio file
            start_ms: Start position in milliseconds
            duration_ms: Duration to decode (None for full track)
            
        Returns:
            Raw PCM audio data or None on error
        """
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return None
        
        if not self.is_supported(file_path):
            logger.error(f"Unsupported format: {file_path}")
            return None
        
        try:
            if AudioSegment is None:
                logger.error("pydub not available")
                return None
            
            audio = AudioSegment.from_file(file_path)
            
            # Apply trimming for gapless playback
            if start_ms > 0:
                audio = audio[start_ms:]
            if duration_ms is not None:
                audio = audio[:duration_ms]
            
            # Export as raw PCM
            pcm_data = audio.raw_data
            return pcm_data
            
        except Exception as e:
            logger.error(f"Decoding error for {file_path}: {e}")
            return None
    
    def get_audio_info(self, file_path: str) -> Optional[AudioInfo]:
        """
        Extract metadata and audio properties from file.
        
        Args:
            file_path: Absolute path to audio file
            
        Returns:
            AudioInfo object or None on error
        """
        # Check cache first
        if file_path in self._cache:
            return self._cache[file_path]
        
        if not os.path.exists(file_path):
            return None
        
        try:
            if MutagenFile is None:
                logger.error("mutagen not available")
                return None
            
            # Parse metadata
            audio = MutagenFile(file_path, easy=True)
            if audio is None:
                logger.warning(f"Could not parse metadata: {file_path}")
                audio = {}
            
            # Extract common tags (handles different tag formats)
            track_title = self._get_tag(audio, 'title') or Path(file_path).stem
            artist = self._get_tag(audio, 'artist') or 'Unknown Artist'
            album = self._get_tag(audio, 'album') or 'Unknown Album'
            genre = self._get_tag(audio, 'genre') or 'Unknown'
            
            track_number = int(self._get_tag(audio, 'tracknumber', 0))
            disc_number = int(self._get_tag(audio, 'discnumber', 1))
            year = self._get_int_tag(audio, 'date') or self._get_int_tag(audio, 'year')
            
            # Get audio properties
            info = audio.info if hasattr(audio, 'info') else audio
            
            duration_ms = int(info.length * 1000) if hasattr(info, 'length') else 0
            bitrate_kbps = int(info.bitrate / 1000) if hasattr(info, 'bitrate') else 0
            sample_rate_hz = info.sample_rate if hasattr(info, 'sample_rate') else 44100
            
            # Check for embedded artwork
            has_artwork = self._has_embedded_artwork(file_path, audio)
            
            # Extract ReplayGain tags if present
            replaygain_track_gain = self._get_replaygain(audio, 'track')
            replaygain_album_gain = self._get_replaygain(audio, 'album')
            
            audio_info = AudioInfo(
                file_path=file_path,
                track_title=track_title,
                artist=artist,
                album=album,
                genre=genre,
                track_number=track_number,
                disc_number=disc_number,
                duration_ms=duration_ms,
                bitrate_kbps=bitrate_kbps,
                sample_rate_hz=sample_rate_hz,
                file_extension=Path(file_path).suffix.lower(),
                year=year,
                has_artwork=has_artwork,
                replaygain_track_gain=replaygain_track_gain,
                replaygain_album_gain=replaygain_album_gain
            )
            
            # Cache the result
            self._cache[file_path] = audio_info
            return audio_info
            
        except Exception as e:
            logger.error(f"Error extracting metadata from {file_path}: {e}")
            return None
    
    def _get_tag(self, audio: Any, key: str, default: Any = None) -> Any:
        """Safely extract a tag value from mutagen audio object."""
        try:
            if isinstance(audio, dict):
                value = audio.get(key, default)
            elif hasattr(audio, 'get'):
                value = audio.get(key, default)
            else:
                value = default
            
            if value is None:
                return default
            
            # Handle list values (common in mutagen)
            if isinstance(value, list) and len(value) > 0:
                return str(value[0])
            
            return str(value) if value else default
        except Exception:
            return default
    
    def _get_int_tag(self, audio: Any, key: str) -> Optional[int]:
        """Extract integer tag value."""
        try:
            value = self._get_tag(audio, key)
            if value:
                # Handle "2023-01-01" format
                return int(str(value)[:4])
        except Exception:
            pass
        return None
    
    def _has_embedded_artwork(self, file_path: str, audio: Any) -> bool:
        """Check if file has embedded artwork."""
        try:
            ext = Path(file_path).suffix.lower()
            
            if ext == '.mp3' and hasattr(audio, 'tags'):
                return 'APIC:' in str(audio.tags) if audio.tags else False
            elif ext in ['.flac'] and hasattr(audio, 'pictures'):
                return len(audio.pictures) > 0 if audio.pictures else False
            elif ext in ['.m4a', '.mp4'] and hasattr(audio, 'tags'):
                return 'covr' in str(audio.tags) if audio.tags else False
            
            return False
        except Exception:
            return False
    
    def _get_replaygain(self, audio: Any, gain_type: str) -> Optional[float]:
        """Extract ReplayGain value from metadata."""
        try:
            # Try various ReplayGain tag formats
            tag_keys = [
                f'replaygain_{gain_type}_gain',
                f'{gain_type}_gain',
                f'REPLAYGAIN_{gain_type.upper()}_GAIN'
            ]
            
            for key in tag_keys:
                value = self._get_tag(audio, key)
                if value:
                    return float(str(value).replace('dB', '').strip())
            
            return None
        except Exception:
            return None
    
    def clear_cache(self, file_path: Optional[str] = None):
        """Clear decoder cache."""
        if file_path:
            self._cache.pop(file_path, None)
        else:
            self._cache.clear()
    
    def extract_artwork(self, file_path: str) -> Optional[bytes]:
        """
        Extract embedded artwork bytes from audio file.
        
        Returns:
            JPEG/PNG image data or None
        """
        try:
            if MutagenFile is None:
                return None
            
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
            logger.error(f"Error extracting artwork from {file_path}: {e}")
            return None
