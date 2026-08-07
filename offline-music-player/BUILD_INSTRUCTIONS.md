# Build Instructions for Offline Music Player

## Prerequisites

- **Python 3.9+** (64-bit recommended)
- **pip** (Python package manager)
- **Windows 10/11** (for full functionality including WASAPI, SMTC, global hotkeys)

## Installation Steps

### 1. Clone or Navigate to Project

```bash
cd offline-music-player
```

### 2. Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
# Install core dependencies
pip install -r requirements.txt

# Or install from pyproject.toml
pip install -e .

# For Windows-specific features (SMTC, global hotkeys, Discord RPC)
pip install -e ".[windows]"

# For development
pip install -e ".[dev]"
```

### 4. Run the Application

```bash
# From project root
python -m src.main

# Or after installation
music-player
```

## Building Distribution Package

### Using pip/setuptools

```bash
# Install build tools
pip install build wheel

# Build source distribution and wheel
python -m build

# This creates:
# - dist/offline_music_player-1.0.0.tar.gz (source distribution)
# - dist/offline_music_player-1.0.0-py3-none-any.whl (wheel)
```

### Install Built Package

```bash
pip install dist/offline_music_player-1.0.0-py3-none-any.whl
```

## Windows-Specific Build (Executable)

### Using PyInstaller

```bash
# Install PyInstaller
pip install pyinstaller

# Create single executable
pyinstaller --onefile --windowed --name "MusicPlayer" src/main.py

# Or with additional options for better Windows integration
pyinstaller ^
    --onefile ^
    --windowed ^
    --name "MusicPlayer" ^
    --icon=assets/icon.ico ^
    --add-data "src;src" ^
    --hidden-import=aiosqlite ^
    --hidden-import=mutagen ^
    src/main.py
```

The executable will be in `dist/MusicPlayer.exe`

## Development Setup

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black src/ tests/

# Lint code
flake8 src/

# Type checking
mypy src/
```

## Project Structure

```
offline-music-player/
├── src/                      # Source code
│   ├── main.py              # Entry point
│   ├── audio/               # Audio engine (Phase 1)
│   │   ├── engine.py        # Core playback engine
│   │   ├── decoder.py       # Multi-format decoder
│   │   ├── dsp.py           # EQ, crossfade, ReplayGain
│   │   └── player_state.py  # State management
│   ├── database/            # Database layer (Phase 2)
│   │   ├── manager.py       # Async DB operations
│   │   ├── schema.py        # SQLite schema
│   │   ├── models.py        # Data models
│   │   ├── tag_parser.py    # Metadata extraction
│   │   └── filesystem_watcher.py  # Directory monitoring
│   ├── ui/                  # UI components (Phase 3)
│   │   ├── application.py   # App coordinator
│   │   ├── main_window.py   # Main window layout
│   │   └── components.py    # UI components
│   ├── intelligence/        # Smart features (Phase 4)
│   │   ├── mix_engine.py    # Daily mixes
│   │   ├── smart_playlists.py  # Boolean rules
│   │   └── analytics.py     # Listening stats
│   ├── os_integration/      # Windows integration (Phase 4)
│   │   ├── smtc.py          # Media controls
│   │   ├── hotkeys.py       # Global shortcuts
│   │   └── discord_rpc.py   # Discord presence
│   └── utils/               # Utilities
│       ├── cache.py         # Artwork caching
│       └── helpers.py       # Helper functions
├── tests/                   # Test files
├── assets/                  # Icons, images
├── requirements.txt         # Dependencies
├── pyproject.toml          # Project metadata
├── README.md               # Documentation
└── BUILD_INSTRUCTIONS.md   # This file
```

## Configuration

The application stores data in:
- **Database**: `~/.offline_music_player/music_library.db`
- **Artwork Cache**: `~/.offline_music_player/artwork_cache/`
- **Logs**: `music_player.log` (in current directory)

## Troubleshooting

### Import Errors
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

### Audio Playback Issues
- Ensure you have the correct audio drivers installed
- On Windows, check that WASAPI exclusive mode is supported by your audio device
- For ASIO support, install the appropriate ASIO drivers for your audio interface

### Database Errors
```bash
# Delete and recreate database
rm ~/.offline_music_player/music_library.db
# Restart application to recreate schema
```

## Performance Optimization

For libraries with 100,000+ tracks:
1. Ensure SSD storage for database
2. Increase SQLite cache size in `schema.py`
3. Enable WAL mode for better concurrent access
4. Consider artwork cache cleanup periodically

## License

MIT License - See LICENSE file for details
