"""
Digital Signal Processing Module

Provides:
- 10-band graphic equalizer (32Hz - 16kHz)
- Crossfader engine (1-12 seconds, linear/logarithmic)
- ReplayGain loudness normalization
"""

import numpy as np
from typing import List, Optional
from enum import Enum, auto
import logging

logger = logging.getLogger(__name__)


class EQBand(Enum):
    """10-band equalizer frequency bands."""
    BAND_32HZ = 0      # 32 Hz
    BAND_64HZ = 1      # 64 Hz
    BAND_125HZ = 2     # 125 Hz
    BAND_250HZ = 3     # 250 Hz
    BAND_500HZ = 4     # 500 Hz
    BAND_1KHZ = 5      # 1 kHz
    BAND_2KHZ = 6      # 2 kHz
    BAND_4KHZ = 7      # 4 kHz
    BAND_8KHZ = 8      # 8 kHz
    BAND_16KHZ = 9     # 16 kHz


# Standard ISO center frequencies for 10-band EQ
EQ_FREQUENCIES = [32, 64, 125, 250, 500, 1000, 2000, 4000, 8000, 16000]


class CrossfadeCurve(Enum):
    """Crossfade curve types."""
    LINEAR = auto()
    LOGARITHMIC = auto()


class Equalizer:
    """
    10-band graphic equalizer with preset management.
    
    Frequency bands: 32Hz, 64Hz, 125Hz, 250Hz, 500Hz, 1kHz, 2kHz, 4kHz, 8kHz, 16kHz
    Gain range: -12 dB to +12 dB per band
    """
    
    # Preset configurations (gains for each band in dB)
    PRESETS = {
        'Flat': [0.0] * 10,
        'Bass Boost': [6.0, 5.0, 3.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        'Treble Boost': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 2.0, 4.0, 5.0, 6.0],
        'Vocal': [0.0, 0.0, 2.0, 4.0, 4.0, 3.0, 1.0, 0.0, 0.0, 0.0],
        'Rock': [4.0, 3.0, 1.0, 2.0, 0.0, 0.0, 2.0, 3.0, 4.0, 4.0],
        'Jazz': [3.0, 2.0, 1.0, 2.0, 1.0, 2.0, 1.0, 2.0, 3.0, 3.0],
        'Classical': [4.0, 3.0, 2.0, 1.0, 0.0, 0.0, 1.0, 2.0, 3.0, 4.0],
        'Electronic': [5.0, 4.0, 2.0, 1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0],
        'Pop': [2.0, 3.0, 3.0, 2.0, 1.0, 0.0, 1.0, 2.0, 3.0, 3.0],
        'Hip-Hop': [5.0, 4.0, 3.0, 1.0, 0.0, 0.0, 1.0, 2.0, 3.0, 4.0],
    }
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.gains: List[float] = [0.0] * 10  # dB per band
        self.preamp_gain: float = 0.0  # Master pre-amp in dB
        self._current_preset: str = 'Flat'
        
        # Pre-calculate filter coefficients
        self._update_coefficients()
    
    def set_gain(self, band: EQBand, gain_db: float):
        """
        Set gain for a specific EQ band.
        
        Args:
            band: EQ band index or enum
            gain_db: Gain in dB (-12 to +12)
        """
        if isinstance(band, EQBand):
            band_idx = band.value
        else:
            band_idx = int(band)
        
        if not 0 <= band_idx < 10:
            raise ValueError(f"Invalid band index: {band_idx}")
        
        # Clamp gain to valid range
        gain_db = max(-12.0, min(12.0, gain_db))
        self.gains[band_idx] = gain_db
        self._current_preset = 'Custom'
        self._update_coefficients()
    
    def set_gains(self, gains: List[float]):
        """Set all EQ band gains at once."""
        if len(gains) != 10:
            raise ValueError("Must provide exactly 10 gain values")
        
        self.gains = [max(-12.0, min(12.0, g)) for g in gains]
        self._current_preset = 'Custom'
        self._update_coefficients()
    
    def load_preset(self, preset_name: str) -> bool:
        """
        Load an EQ preset by name.
        
        Args:
            preset_name: Name of preset (case-insensitive)
            
        Returns:
            True if preset loaded successfully
        """
        # Case-insensitive matching
        for name, gains in self.PRESETS.items():
            if name.lower() == preset_name.lower():
                self.gains = gains.copy()
                self._current_preset = name
                self._update_coefficients()
                logger.info(f"Loaded EQ preset: {name}")
                return True
        
        logger.warning(f"EQ preset not found: {preset_name}")
        return False
    
    def get_current_preset(self) -> str:
        """Get current preset name."""
        return self._current_preset
    
    def set_preamp(self, gain_db: float):
        """
        Set master pre-amp gain.
        
        Args:
            gain_db: Pre-amp gain in dB (-12 to +12)
        """
        self.preamp_gain = max(-12.0, min(12.0, gain_db))
        self._update_coefficients()
    
    def _update_coefficients(self):
        """Update internal filter coefficients based on current settings."""
        # In a real implementation, this would calculate biquad filter coefficients
        # for each band using the sample rate and gain values
        pass
    
    def apply(self, audio_data: np.ndarray) -> np.ndarray:
        """
        Apply EQ processing to audio data.
        
        Args:
            audio_data: Numpy array of audio samples (float32, -1.0 to 1.0)
            
        Returns:
            Processed audio data
        """
        if len(audio_data) == 0:
            return audio_data
        
        # Convert pre-amp to linear gain
        linear_preamp = 10 ** (self.preamp_gain / 20.0)
        
        # Apply pre-amp
        output = audio_data * linear_preamp
        
        # In a real implementation, this would apply IIR/FIR filters for each band
        # For now, we'll just apply simple gain scaling per frequency range
        # using FFT-based processing
        
        # Simple placeholder implementation
        for band_idx, gain_db in enumerate(self.gains):
            if gain_db != 0.0:
                linear_gain = 10 ** (gain_db / 20.0)
                # Apply band-specific gain (simplified)
                # Real implementation would use proper crossover filters
                pass
        
        return output
    
    def get_frequency_response(self) -> List[float]:
        """
        Get current frequency response curve.
        
        Returns:
            List of gain values at standard frequencies
        """
        return self.gains.copy()


class Crossfader:
    """
    Audio crossfader with adjustable duration and curve type.
    
    Supports linear and logarithmic fade curves for smooth transitions.
    """
    
    def __init__(self, duration_seconds: float = 0.0, curve: CrossfadeCurve = CrossfadeCurve.LINEAR):
        self.duration_seconds = max(0.0, min(12.0, duration_seconds))
        self.curve = curve
    
    def set_duration(self, duration_seconds: float):
        """
        Set crossfade duration.
        
        Args:
            duration_seconds: Duration in seconds (0-12)
        """
        self.duration_seconds = max(0.0, min(12.0, duration_seconds))
    
    def set_curve(self, curve: CrossfadeCurve):
        """Set crossfade curve type."""
        self.curve = curve
    
    def get_fade_gains(self, num_samples: int, sample_rate: int) -> tuple:
        """
        Calculate fade-in and fade-out gain envelopes.
        
        Args:
            num_samples: Number of samples in overlap region
            sample_rate: Audio sample rate in Hz
            
        Returns:
            Tuple of (fade_in_gains, fade_out_gains) as numpy arrays
        """
        if self.duration_seconds <= 0:
            # No crossfade - hard cut
            fade_in = np.ones(num_samples, dtype=np.float32)
            fade_out = np.zeros(num_samples, dtype=np.float32)
            return fade_in, fade_out
        
        # Calculate number of samples for crossfade duration
        crossfade_samples = int(self.duration_seconds * sample_rate)
        crossfade_samples = min(crossfade_samples, num_samples)
        
        # Create time vector (0 to 1)
        t = np.linspace(0, 1, crossfade_samples, dtype=np.float32)
        
        # Calculate fade curves
        if self.curve == CrossfadeCurve.LINEAR:
            fade_in_curve = t
            fade_out_curve = 1.0 - t
        elif self.curve == CrossfadeCurve.LOGARITHMIC:
            # Logarithmic curve for more natural-sounding crossfade
            fade_in_curve = np.power(t, 0.5)  # Square root curve
            fade_out_curve = np.power(1.0 - t, 0.5)
        else:
            fade_in_curve = t
            fade_out_curve = 1.0 - t
        
        # Build full gain arrays
        fade_in = np.zeros(num_samples, dtype=np.float32)
        fade_out = np.ones(num_samples, dtype=np.float32)
        
        fade_in[:crossfade_samples] = fade_in_curve
        fade_out[-crossfade_samples:] = fade_out_curve[::-1]
        
        return fade_in, fade_out
    
    def crossfade(self, audio_a: np.ndarray, audio_b: np.ndarray, 
                  sample_rate: int) -> np.ndarray:
        """
        Apply crossfade between two audio segments.
        
        Args:
            audio_a: Outgoing audio (numpy array)
            audio_b: Incoming audio (numpy array)
            sample_rate: Sample rate in Hz
            
        Returns:
            Crossfaded audio segment
        """
        if self.duration_seconds <= 0:
            # No crossfade - concatenate
            return np.concatenate([audio_a, audio_b])
        
        # Calculate overlap samples
        overlap_samples = int(self.duration_seconds * sample_rate)
        overlap_samples = min(overlap_samples, len(audio_a), len(audio_b))
        
        if overlap_samples <= 0:
            return np.concatenate([audio_a, audio_b])
        
        # Get fade curves
        fade_in, fade_out = self.get_fade_gains(overlap_samples, sample_rate)
        
        # Extract overlap regions
        end_a = audio_a[-overlap_samples:]
        start_b = audio_b[:overlap_samples]
        
        # Apply crossfade
        crossfaded = (end_a * fade_out) + (start_b * fade_in)
        
        # Combine: non-overlapping parts + crossfaded section
        result = np.concatenate([
            audio_a[:-overlap_samples],
            crossfaded,
            audio_b[overlap_samples:]
        ])
        
        return result


class ReplayGain:
    """
    ReplayGain loudness normalization processor.
    
    Applies track and album gain adjustments to achieve consistent
    perceived loudness without clipping.
    """
    
    TARGET_LOUDNESS_DB = -18.0  # Target loudness in dBFS
    MAX_PEAK_DB = 0.0  # Maximum peak level (0 dBFS)
    
    def __init__(self, enable_album_mode: bool = False):
        self.enable_album_mode = enable_album_mode
        self.track_gain_db: float = 0.0
        self.album_gain_db: float = 0.0
        self.peak_scale: float = 1.0
    
    def set_track_gain(self, gain_db: float):
        """Set track replay gain adjustment in dB."""
        self.track_gain_db = gain_db
    
    def set_album_gain(self, gain_db: float):
        """Set album replay gain adjustment in dB."""
        self.album_gain_db = gain_db
    
    def set_peak_scale(self, peak_scale: float):
        """
        Set peak scale factor to prevent clipping.
        
        Args:
            peak_scale: Scale factor (typically from ReplayGain metadata)
        """
        self.peak_scale = peak_scale
    
    def get_adjustment_gain(self) -> float:
        """
        Get the total gain adjustment to apply.
        
        Returns:
            Gain adjustment in dB
        """
        if self.enable_album_mode:
            return self.album_gain_db
        else:
            return self.track_gain_db
    
    def apply_normalization(self, audio_data: np.ndarray) -> np.ndarray:
        """
        Apply ReplayGain normalization to audio data.
        
        Args:
            audio_data: Input audio samples (float32, -1.0 to 1.0)
            
        Returns:
            Normalized audio data
        """
        if len(audio_data) == 0:
            return audio_data
        
        # Get adjustment gain
        adjustment_db = self.get_adjustment_gain()
        
        # Convert to linear gain
        linear_gain = 10 ** (adjustment_db / 20.0)
        
        # Apply gain
        output = audio_data * linear_gain
        
        # Apply peak scaling to prevent clipping
        if self.peak_scale < 1.0:
            output *= self.peak_scale
        
        # Hard clip protection
        output = np.clip(output, -1.0, 1.0)
        
        return output
    
    @staticmethod
    def calculate_gain(current_loudness_db: float) -> float:
        """
        Calculate required gain to reach target loudness.
        
        Args:
            current_loudness_db: Current measured loudness in dB
            
        Returns:
            Required gain adjustment in dB
        """
        return ReplayGain.TARGET_LOUDNESS_DB - current_loudness_db
